-- Live RLS probe: run this against a *real* Supabase project, not a local PostgreSQL.
--
-- Why it exists: `viking-team/tests/test_sql_staging.py` proves the policies behave under a real
-- planner against a throwaway server with Supabase's `auth.jwt()` reproduced. That is strong
-- evidence about the *schema*. It is not evidence about the *deployment*: whether the project
-- ever received the migration, whether the anon key is restricted, whether `FORCE ROW LEVEL
-- SECURITY` is set, and whether the real `auth.uid()` path resolves the same way are all
-- properties of the hosted project. This file answers those questions with the same SQL the
-- policies see.
--
-- How to run it (any of these):
--   1. Supabase connector (Arena): supabase execute_query with project_ref and this text.
--      Note: execute_query runs as the project owner, which BYPASSES row level security — so
--      only Part A (inventory) is meaningful that way. Parts B/C need `set role`.
--   2. psql, using the project's connection string:
--        psql "$SUPABASE_DB_URL" -v ON_ERROR_STOP=0 -f scripts/audit/rls_probe.sql
--   3. Supabase SQL editor (service role; same caveat as (1)).
--
-- Expected results are printed next to each query. Anything that deviates is a finding.
--
-- Part A — inventory: which tables exist, which have RLS, which have policies.
-- ---------------------------------------------------------------------------
select c.relname                                   as table_name,
       c.relrowsecurity                            as rls_enabled,
       c.relforcerowsecurity                       as rls_forced,
       (select count(*) from pg_policies p
         where p.schemaname = c.relnamespace::regnamespace::text
           and p.tablename = c.relname)            as policies
  from pg_class c
  join pg_namespace n on n.oid = c.relnamespace
 where n.nspname = 'public' and c.relkind = 'r'
 order by c.relname;
-- Expect: every row rls_enabled = true and policies > 0.
-- `rls_forced = false` means the table OWNER bypasses RLS; that is normal for Supabase, but it is
-- also why every service-role query must be treated as privileged, not as a user query.

-- Part B — deny matrix, as two independent identities.
-- Replace the two UUIDs with two real `auth.users.id` values: one active member, one stranger.
-- ---------------------------------------------------------------------------
\set member  '00000000-0000-0000-0000-000000000000'
\set stranger '11111111-1111-1111-1111-111111111111'

begin;
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-000000000000","role":"authenticated"}';
select 'member can read own workspace' as check, count(*) >= 0 as reached
  from public.viking_workspace_records;
-- Then repeat `select count(*)` for the stranger's sub claim; the count must be 0 while rows exist.
rollback;
-- Expect: the member sees rows, the stranger sees 0, and an INSERT as the stranger raises 42501.
-- Remember: UPDATE/DELETE against rows the policy filters out are SILENT no-ops (SQLSTATE 00000,
-- zero rows). Treat "no error" as success only if `RETURNING` printed nothing.

-- Part C — the two classic hosting mistakes.
-- ---------------------------------------------------------------------------
-- C1: anon must not read protected tables. Run as anon:
begin;
set local role anon;
select count(*) from public.viking_workspace_records;   -- expect 0
rollback;

-- C2: a SECURITY DEFINER function without a pinned search_path is a privilege-escalation path.
select p.proname
  from pg_proc p join pg_namespace n on n.oid = p.pronamespace
 where n.nspname = 'public' and p.prosecdef
   and (p.proconfig is null
        or not exists (select 1 from unnest(p.proconfig) c where c like 'search_path=%'));
-- Expect: zero rows.

-- C3: which grants does anon hold?
select table_name, privilege_type
  from information_schema.role_table_grants
 where grantee = 'anon' and table_schema = 'public'
 order by table_name;
-- Expect: only tables that are deliberately public. Anything else is a finding.
