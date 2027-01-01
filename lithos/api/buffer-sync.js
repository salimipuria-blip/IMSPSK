// The Lithos Supabase project. Neither value is a secret: the dashboard ships the same pair in
// index.html (RLS, not key secrecy, protects the data), which is why they may sit in the bundle.
// They are still a *pair* that must never drift, so they are declared once here, exported for the
// drift test, and overridable from the environment for a staging project or a rotation.
export const LITHOS_SUPABASE = {
  url: 'https://aupkeramhsufnmhkbihl.supabase.co',
  key: 'sb_publishable_iGffpPBxQqUNzNn-dVANOQ_NxXJebC-',
};
// Read per call rather than at import: the function is imported once by the platform and by tests
// that swap the environment between cases. Trailing slashes are stripped so joins stay single.
const supabase = () => ({
  url: String(process.env.SUPABASE_URL || LITHOS_SUPABASE.url).replace(/\/+$/, ''),
  key: String(process.env.SUPABASE_PUBLISHABLE_KEY || LITHOS_SUPABASE.key),
});

// Every outbound call has a deadline below the function's maxDuration (30s, vercel.json), so a hung
// Buffer/Supabase request ends in a recorded error instead of a silent platform kill.
const TIMEOUT_MS=10000;
const deadline=()=>AbortSignal.timeout(TIMEOUT_MS);

async function gql(key,query,variables={}) {
  const r=await fetch('https://api.buffer.com',{method:'POST',signal:deadline(),headers:{'Content-Type':'application/json',Authorization:'Bearer '+key},body:JSON.stringify({query,variables})});
  const p=await r.json().catch(()=>({}));
  // Distinct codes so the dashboard can tell "we are rate limited" from "Buffer is broken" —
  // neither is retried here, but an operator needs to know which one to act on.
  if(r.status===429){const e=new Error('Buffer API 429 (rate limited)');e.code='BUFFER_RATE_LIMITED';throw e}
  if(r.status>=500){const e=new Error('Buffer API '+r.status+' (upstream error)');e.code='BUFFER_UPSTREAM_ERROR';throw e}
  if(!r.ok||p.errors?.length) throw new Error(p.errors?.[0]?.message||('Buffer API '+r.status));
  return p.data;
}
async function rpc(name,args,token){
  const {url,key}=supabase();
  const r=await fetch(url+'/rest/v1/rpc/'+name,{method:'POST',signal:deadline(),headers:{apikey:key,Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify(args||{})});
  const t=await r.text();
  if(!r.ok){let m=t;try{m=JSON.parse(t)?.message||t}catch{}throw new Error(m||('Supabase RPC '+r.status))}
  if(!t)return null;try{return JSON.parse(t)}catch{return t}
}
class HttpError extends Error{constructor(status,message){super(message);this.status=status}}
// Returns the Supabase user for this session. A network failure is a 503 (Supabase unreachable),
// not a 401 - telling the owner to sign in again would hide the real outage.
async function validate(token){
  const {url,key}=supabase();
  let r;
  try{r=await fetch(url+'/auth/v1/user',{signal:deadline(),headers:{apikey:key,Authorization:'Bearer '+token}})}
  catch(e){throw new HttpError(503,'Supabase auth unreachable: '+(e.message||e))}
  if(!r.ok) throw new HttpError(401,'Lithos session expired. Sign in again.');
  return r.json().catch(()=>({}));
}
// Owner gate. Any account of the Supabase project has a valid session, so a session alone must not
// spend the Buffer quota or reach the ingest RPC. LITHOS_OWNER_EMAILS (comma-separated, Vercel env)
// is the server-side allowlist; unset means nobody passes (fail closed).
const ownerEmails=()=>String(process.env.LITHOS_OWNER_EMAILS||'').split(',').map(x=>x.trim().toLowerCase()).filter(Boolean);
function assertOwner(user){
  const allow=ownerEmails();
  if(!allow.length) throw new HttpError(403,'LITHOS_OWNER_EMAILS not configured');
  const email=String(user?.email||'').toLowerCase();
  if(!email||!allow.includes(email)) throw new HttpError(403,'Not a Lithos owner');
}
// A metric Buffer reports must be a finite number. Absent stays 0 (the dashboard has the
// `followers_supported` flag for that), but a *reported* value like "n/a" must not be coerced:
// `Number('n/a')` is NaN, `Math.round(NaN)` is NaN and `JSON.stringify(NaN)` is null, so the
// integer column would reject the insert — after the sync had already looked successful.
const reported=(m,t)=>(m||[]).find(x=>x.type===t);
const val=(m,t)=>Number(reported(m,t)?.value??0);
// Why a metric has three states, not two:
//   absent / explicit null  -> Buffer does not report it; store 0 and let `followers_supported`
//                              (or its siblings) tell the dashboard not to draw a number.
//   present but unparseable -> "", "   ", "n/a", Infinity, null-ish -> refuse the whole payload:
//                              `Number('')` is 0 and `Number('   ')` is 0, which would look like a
//                              real drop to zero, and `JSON.stringify(NaN)` is null, which the
//                              integer column rejects after the sync already looked successful.
//   present and numeric     -> may still be out of range for the columns; see below.
const INT4_MAX=2147483647;
// Only a finite number or a non-blank numeric string counts as reported. Everything else is
// refused — including `true` (Number(true) === 1) and `[]` (Number([]) === 0), which coerce to
// perfectly good-looking integers.
const unparseable=(m,t)=>{
  const hit=reported(m,t); if(!hit||hit.value==null) return false;
  const v=hit.value;
  if(typeof v==='number') return !Number.isFinite(v);
  if(typeof v==='string') return v.trim()===''||!Number.isFinite(Number(v));
  return true;
};
// Postgres integer columns hold at most 2147483647 and a negative count is meaningless.
const outOfRange=(m,t)=>{
  const hit=reported(m,t); if(!hit||hit.value==null) return false;
  if(unparseable(m,t)) return false;
  const n=Math.round(Number(hit.value));
  return n<0||n>INT4_MAX;
};

export default async function handler(req,res){
  if(req.method!=='POST') return res.status(405).json({error:'POST only'});
  const h=req.headers.authorization||'',token=h.startsWith('Bearer ')?h.slice(7):'';
  if(!token) return res.status(401).json({error:'Missing Lithos session'});
  try{assertOwner(await validate(token))}catch(e){return res.status(e.status||401).json({error:e.message||'Lithos session invalid'})}

  // ============================================================================
  // RECONSTRUCTED TAIL — the original body past this point was lost during source
  // recovery. Persistence uses the RPCs that exist in the Lithos Supabase project:
  //   lithos_ingest_buffer_snapshot(p_payload jsonb)  -> inserts the snapshot (the whole
  //     payload is kept as `metadata`) and marks the buffer source 'connected'
  //   lithos_set_buffer_sync_state(p_status text, p_error text)
  // Still UNVERIFIED: the Buffer GraphQL query and metric `type` keys below.
  // ============================================================================
  const markError=async message=>{try{await rpc('lithos_set_buffer_sync_state',{p_status:'error',p_error:String(message).slice(0,500)},token)}catch{}};
  const bufferKey=process.env.BUFFER_API_KEY;
  if(!bufferKey){
    await markError('BUFFER_API_KEY not configured');
    return res.status(500).json({error:'BUFFER_API_KEY not configured'});
  }
  try{
    // TODO(verify): exact Buffer GraphQL query and response shape.
    const data=await gql(bufferKey,'query { account { channels { id name metrics { type value } } } }');
    const channel=data?.account?.channels?.[0]||{};
    const metrics=Array.isArray(channel.metrics)?channel.metrics:[];
    // A generated dashboard must never show invented numbers. When the (still unverified) query
    // returns no channel or no metrics, writing the snapshot would store zeros and mark the source
    // 'connected' - indistinguishable from a real drop to zero. Refuse and keep the error visible.
    if(!channel.id||!metrics.length){
      const detail='Buffer returned no channel metrics; the GraphQL query or token scope is unverified';
      await markError(detail);
      return res.status(502).json({error:detail,code:'BUFFER_SHAPE_UNVERIFIED',received:{channels:Array.isArray(data?.account?.channels)?data.account.channels.length:0}});
    }
    const COUNT_METRICS=['followers','reach','impressions','saves','shares','comments'];
    const broken=COUNT_METRICS.filter(t=>unparseable(metrics,t));
    if(broken.length){
      const detail='Buffer reported non-numeric values for: '+broken.join(', ');
      await markError(detail);
      return res.status(502).json({error:detail,code:'BUFFER_METRIC_UNPARSEABLE',fields:broken});
    }
    const ranged=COUNT_METRICS.filter(t=>outOfRange(metrics,t));
    if(ranged.length){
      const detail='Buffer reported out-of-range values for: '+ranged.join(', ');
      await markError(detail);
      return res.status(502).json({error:detail,code:'BUFFER_METRIC_OUT_OF_RANGE',fields:ranged});
    }
    const payload={
      captured_at:new Date().toISOString(),
      channel_id:channel.id??null,
      channel_name:channel.name??null,
      // Count columns are integer in Postgres; a fractional value would fail the insert.
      followers:Math.round(val(metrics,'followers')),
      reach:Math.round(val(metrics,'reach')),
      impressions:Math.round(val(metrics,'impressions')),
      saves:Math.round(val(metrics,'saves')),
      shares:Math.round(val(metrics,'shares')),
      comments:Math.round(val(metrics,'comments')),
      engagement_rate:val(metrics,'engagement_rate'),
      avg_watch_time_seconds:val(metrics,'avg_watch_time_seconds'),
      // The dashboard hides the follower count when Buffer does not report it.
      // A metric row with a null value means Buffer does not report it: claiming support would
      // make the dashboard draw a 0 that nobody measured.
      followers_supported:metrics.some(x=>x.type==='followers'&&x.value!=null)
    };
    const snapshotId=await rpc('lithos_ingest_buffer_snapshot',{p_payload:payload},token);
    return res.status(200).json({ok:true,snapshotId,snapshot:payload});
  }catch(e){
    await markError(e.message||'Buffer sync failed');
    return res.status(502).json({error:e.message||'Buffer sync failed',...(e.code?{code:e.code}:{})});
  }
}
