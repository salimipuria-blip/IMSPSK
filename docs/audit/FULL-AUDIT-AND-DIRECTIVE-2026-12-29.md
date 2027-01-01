# ممیزی کامل و دستور اجرایی — ۲۰۲۶-۱۲-۲۹

> **دامنه:** (۱) ممیزی دقیق مخزن `IMSPSK` روی شاخهٔ `arena/3fdf670a-imspsk` @ `efa04eb4`؛ (۲) ممیزی وضعیت مأموریت `IMS_REAL_WORKER_MINIMAL_BOOTSTRAP` برای مخزن `salimipuria-blip/Puria-Salimi-INFINITY-MEGA-SKILL-`؛ (۳) دستور کامل اجرایی W01–W06 با گیت‌ها و شاهد.
>
> **قاعدهٔ این سند:** هر عدد با فرمانی که در همین نشست اجرا شد همراه است. هر چیزی که اجرا نشده، `UNVERIFIED` یا `BLOCKED` نوشته شده. هیچ «انجام شد» بدون خروجی نیست.

---

## بخش ۱ — ممیزی IMSPSK (اجرای تازه امروز)

### ۱.۱ وضعیت دقیق مخزن

| مورد | مقدار | شاهد |
|---|---|---|
| شاخه | `arena/3fdf670a-imspsk` | `git rev-parse --abbrev-ref HEAD` |
| HEAD | `efa04eb4` | `git rev-parse --short HEAD` |
| tree | `abf1c18172ff` | `git rev-parse HEAD^{tree}` |
| working tree | پاک (۰ خط) | `git status --porcelain \| wc -l` |
| base (main) | `befe8d903d56` | `git ls-remote origin refs/heads/main` |
| PR | #200 (draft)، CI: ۳۵ pass / ۰ fail / ۱ skip | `gh pr checks 200` |

### ۱.۲ گیت‌های اجراشده (خروجی واقعی امروز)

| فرمان | نتیجه |
|---|---|
| `python3 -m unittest discover -s tests -p "test_*.py"` | **Ran 207 tests — OK** (41.8s) |
| `PATH=.venv/bin:$PATH bash scripts/audit/run_scans.sh` | **failures: 0 · skipped (tool missing): 0** |
| `.venv/bin/python -m unittest discover -s viking-team/tests -p test_sql_staging.py` | **Ran 8 tests — OK** (5.99s، PostgreSQL واقعی) |
| `PATH=.venv/bin:$PATH node scripts/verify.mjs` | **۴۰ pass · ۰ fail · ۲ skip محلی** (241s) |

دو skip محلی `verify.mjs` و علتشان (نه «سبز»، بلکه خارج از این میزبان):

| step | علت | مسیر واقعی |
|---|---|---|
| `fjcod-e2e` | دانلود مرورگر واقعی؛ نیاز به `--full` | در CI اجرا می‌شود |
| عنوان/بدنهٔ PR | `PR_TITLE`/`PR_BODY` در محیط نیست | هنگام نوشتن PR |

در همین اجرا `shellcheck -S warning hermes/setup.sh` واقعاً اجرا شد (نه skip)، زیرا `verify.mjs` خودش `.venv/bin` را روی PATH می‌گذارد.

تفصیل `run_scans.sh`:

| مرحله | ابزار / نسخه | نتیجه |
|---|---|---|
| SAST | semgrep **1.190.0** (قواعد محلی پروژه) | ۰ یافته |
| Python security | bandit **1.9.4** | ۰ یافته (۳ هشدار `nosniff`-style: B607 در `scripts/check_commit_identity.py:78`، B607/B603 در `scripts/scan_secrets.py:33` — همه با `# nosec` مستند) |
| Actions hardening | zizmor **1.33.1** | بدون یافته |
| Secrets | detect-secrets **1.5.0** | exit 0 (baseline بازبینی‌شده) |
| Shell | shellcheck (shellcheck-py) | exit 0 |
| Dependencies | npm audit روی ۵ lockfile کامیت‌شده | fjcod / bison / hermes / lithos / viking-team/motion: هیچ advisory بالا یا بحرانی |
| Supply chain | SBOM + provenance | SBOM بازتولید شد، drift مهارت‌ها: ۰ |

### ۱.۳ یافتهٔ محیطی مهم (تکرارشدنی)

`.venv/` و همهٔ `node_modules/` **در snapshot ذخیره نمی‌شوند**. در شروع این دور، همه غایب بودند و باید دوباره نصب می‌شدند. پیامد: هر ادعای «ابزار نصب است» فقط تا پایان همان دور معتبر است؛ سند باید همیشه با فرمان نصب + خروجی نسخه همراه باشد.

فرمان بازسازی (۷۵ ثانیه، هزینهٔ صفر):

```bash
python3 -m venv .venv && .venv/bin/pip install -q semgrep bandit detect-secrets zizmor shellcheck-py pgserver
```

### ۱.۴ آنچه در IMSPSK هنوز باز است

| # | مورد | وضعیت | چرا |
|---|---|---|---|
| O-1 | هش رمز تیمی در `hermes/users.mjs` | باز | تصمیم مالک روی مدل هش |
| O-2 | `BOOKING_PHONE_SHA256` برگشت‌پذیر | باز | تصمیم مالک |
| O-3 | سقف پنج عضو وایکینگ در تغییر ایمیل | **رفع‌شده** | ۸ تست واقعی + تست جهش روی PostgreSQL |
| O-4 | احراز هویت سمت کلاینت fjcod | باز | معماری |
| O-5 | `lithos/api/buffer-sync.js` → `502 BUFFER_SHAPE_UNVERIFIED` | باز | وابسته به upstream |
| O-6 | `/metrics` عمومی | باز | تصمیم مالک |
| B-1 | gitleaks / deno | BLOCKED | `release-assets.githubusercontent.com` در allowlist نیست |
| B-2 | Chromium/Playwright | BLOCKED | CDN بلاک (`Download failure, code=1`) |
| B-3 | قواعد رجیستری Semgrep | BLOCKED | `semgrep.dev` بلاک؛ قواعد محلی اجرا شد |

---

## بخش ۲ — ممیزی مأموریت Worker (مخزن canonical)

### ۲.۱ بلاک اصلی: دسترسی

```
GET /repos/salimipuria-blip/Puria-Salimi-INFINITY-MEGA-SKILL-   -> 403
  x-accepted-github-permissions: metadata=read
  x-oauth-client-id: Iv23lifFg4c9eT1T6hLC      (GitHub App)
GET /repos/salimipuria-blip/IMSPSK                             -> 200   (کنترل)
GET /installation/repositories                                 -> 403
codeload tarball (بی‌توکن)                                     -> 404
git clone (با credential)                                     -> 403 "Write access to repository not granted"
```

توکن نصب **در ابتدای نشست** صادر می‌شود و فهرست مخازنش ثابت است؛ افزودن مخزن در GitHub بدون صدور توکن تازه به این نشست نمی‌رسد.

### ۲.۲ این checkout، مخزن canonical نیست

| ادعای مأموریت | واقعیت این checkout |
|---|---|
| repo `Puria-Salimi-INFINITY-MEGA-SKILL-` | `IMSPSK` |
| branch `claude/p0-core-slice` | `arena/3fdf670a-imspsk` |
| HEAD `55918865` | `efa04eb4` |
| `tools/worker-handoff/workpack.json` | absent |
| `tools/continuation/execution-queue.json` | absent |
| `tools/plan/supervisor.mjs` / `tools/master-agent/*` | absent |
| `LeaseStore` / `bounded-worker` | ۰ فایل (`grep -r` کل checkout) |
| `AGENTS.md` / `docs/DECISION-PROTOCOL.md` | absent |

### ۲.۳ صلاحیت میزبان (مستقل از مخزن، اندازه‌گیری‌شده)

| سنجه | مقدار | پیامد |
|---|---|---|
| cgroup | `cgroup2fs`؛ کنترلرها: `cpuset cpu io memory hugetlb pids` | v2 موجود |
| `/sys/fs/cgroup` برای uid 1001 | **read-only** (ساخت cgroup ناموفق) | delegation نداریم |
| `/sys/fs/cgroup/pids.max` | وجود ندارد | محدودیت pids قابل اعمال نیست |
| `CapEff` | `0000000000000000` | صفر capability |
| `unshare -n` | `Operation not permitted` | جداسازی شبکه ممکن نیست |
| `bwrap` | نصب نیست | sandbox کاربرفضا نداریم |

⇒ **`strict_ready = false`**. تا وقتی میزبان دارای cgroup `pids` delegate‌شده و netns نباشد، **W04 (اجرای کد نامعتمد) BLOCKED** است و تست ۸ باید همین را assert کند.

### ۲.۴ آنچه پیش‌تر با پروسهٔ واقعی اثبات شد (و اکنون باید بازتولید شود)

در دور قبل با پروسه‌های واقعی (PID واقعی، process-group kill، exit code) این‌ها سنجیده و PASS شدند: invocation واقعی، claim اتمیک (`O_EXCL`)، انقضای lease، fencing، timeout (شلیک در ۱۲۰۳ms برای deadline ۱۲۰۰ms)، cancellation، kill درخت پروسه با تأیید مستقل، بازیابی پس از crash، زنجیرهٔ شاهد محتوا-محور، و جداسازی env.

**هشدار صداقت:** فایل‌های آن probe در `/tmp` بودند و با ریست محیط **از بین رفته‌اند**. این‌ها «مشاهدهٔ ثبت‌شده در transcript» هستند، نه شاهد زندهٔ امروز. برای پذیرش باید در `/work` (یا داخل مخزن canonical، پس از دسترسی) بازتولید و به‌عنوان شاهد ماندگار ثبت شوند.

### ۲.۵ هم‌ترازی workspace (انجام‌شده با اجازهٔ مالک)

| گام | نتیجه |
|---|---|
| اثبات برابری محتوا قبل از merge | `checked=44 mismatched=0` + ۲ فایل untracked با هش برابر blob کامیت |
| `git stash push -u` | `stash@{0}` نگه داشته شد (بکاپ) |
| `git merge --ff-only origin/...` | `befe8d90` ⇒ **`efa04eb4`**، `diff=0`، status پاک |

---

## بخش ۳ — دستور کامل اجرایی (W01 → W06)

### پیش‌شرط ورود به هر گام

1. دسترسی به مخزن canonical (`GET /repos/...` باید ۲۰۰ بدهد).
2. checkout تازه، نه حدس: `git clone --depth 50` + `git rev-parse HEAD`.
3. ثبت ۳ پیش‌بینی آزمون‌پذیر (اثر مستقیم / اثر پایین‌دستی / ریسک شکست + سیگنال بازیابی) **قبل از** تغییر.

### W01 — آشتی تازهٔ مخزن و رانتایم (اولویت مطلق)

```bash
R=salimipuria-blip/Puria-Salimi-INFINITY-MEGA-SKILL-
gh api repos/$R --jq '{default_branch,private,pushed_at}'
gh api repos/$R/branches/claude/p0-core-slice --jq '.commit.sha'
gh api repos/$R/compare/main...claude/p0-core-slice \
  --jq '{status,ahead_by,behind_by,merge_base:.merge_base_commit.sha}'
git -C /work/ims status --porcelain
git -C /work/ims rev-parse HEAD^{tree}
git -C /work/ims ls-tree -r HEAD --format='%(objectmode) %(objectname) %(path)' | sha256sum
```

**گیت پذیرش W01:** شاهد مالکِ هماهنگ‌کننده (نه worker) باید این‌ها را ببندد:

- درخت دقیق candidate (`HEAD^{tree}`) + mode همهٔ فایل‌ها
- هش lockfileها و config مؤثر
- digest مجموعهٔ تستِ مورد اعتماد، محاسبه‌شده از **bytes** (نه از خروجی تست)
- لاگ فرایندهای واقعی (PID، argv، cwd، exit/signal، timestamps)
- رد کردن: شاهد ساختگی، فایل تغییر‌کرده، مجموعهٔ خالی یا skip‌شده، اسکریپت تغییر‌یافته

**بلافاصله پس از آن — گام ۴ مأموریت (اصلاح mismatch):**

```bash
git -C /work/ims show HEAD:tools/worker-handoff/workpack.json | sha256sum
git -C /work/ims show HEAD:tools/continuation/execution-queue.json | sha256sum
node -e "const w=require('/work/ims/tools/worker-handoff/workpack.json'); console.log(w.digest ?? w.sha256 ?? Object.keys(w))"
```

قاعده: digest فقط از **bytes کامیت‌شده** محاسبه می‌شود. اگر status، HEAD نامطابق نشان می‌دهد، ادعای «اصلاح شد» ممنوع است. پچ با برچسب `PENDING_SYNC` می‌ماند تا انتشار صریحاً مجاز شود. تست رگرسیون: `node --test tools/continuation/status.test.mjs`.

### W02 — BLOCKED (تا کیفیت‌سنجی کدگذار)

هیچ کاتالوگ/ماک/چت محلی جای «کدگذار واقعی با هزینهٔ صفر» را نمی‌گیرد. رویهٔ ۱۰-وظیفه‌ای پذیرش، پیش‌شرط این گام است.

### W03 — پیاده‌سازی حداقلی (فقط بعد از پذیرش W01)

- ابتدا `core/orchestrator/orchestrator.ts` (claim/fence/heartbeat/cancel) و `core/orchestrator/store.ts` (CAS/fsync) خوانده شود.
- authority موجود **تطبیق** داده شود؛ `LeaseStore` مستقل اگر منبع دوم حقیقت می‌شود حذف یا بازطراحی شود.
- استفادهٔ مجدد از ToolRunner / ToolExecutor / TaskStore / budget meter / secret broker.
- concurrency = ۱، spawn depth = ۰.

ماتریس حداقلی که باید پوشش یابد:

| نیاز | قاعده |
|---|---|
| claim | یک authority، اتمیک، concurrency جهانی ۱ |
| fence | یکنوا وابسته به task + worker + attempt + lease |
| قرارداد worker | فقط contract معتبر، allowed paths/ops، deadline، lease |
| اجرا | allowlist مطلق executable/argv، بدون shell، بدون cwd/env دلخواه، بدون home یا secret |
| لغو | سیگنال فوری، kill نوادگان، تأیید مستقل، ثبت شاهد؛ kill نامطمئن ⇒ BLOCKED |
| وضعیت | RUNNING/heartbeat/timeout/cancel/final از طریق store موجود با CAS؛ worker کهنه نباید بنویسد |
| پایان | هر نتیجهٔ پایانی، lease را قطعی آزاد/باطل کند |
| شاهد | candidate و suite digest را هماهنگ‌کننده از bytes حساب کند؛ worker حق اظهار ندارد؛ `core/shared/redact.ts` اجباری |

### W04 — BLOCKED روی این میزبان

پیش‌نیاز دقیق: میزبان با cgroup `pids` delegate‌شده + جداسازی شبکه (netns) یا sandbox موجود پروژه که واقعاً اعمال شود. بدون آن، دیسپچ کد نامعتمد اجرا نمی‌شود و گیت ضعیف نمی‌شود.

### W05 — بازبینی مستقل

- invocation جداگانهٔ بازبین روی همان candidate منجمد و همان suite.
- بازبین حق ویرایش candidate یا تست‌های مورد اعتماد ندارد.
- تغییر candidate ⇒ همهٔ شاهدهای قبلی باطل.
- خود-پذیرش ممنوع. Postgres واقعی: BLOCKED مگر `IMS_PG_URL` مجاز از قبل موجود باشد (سرویس جدید ساخته نمی‌شود).

### W06 — checkpoint (فقط بعد از سبزی W04/W05)

ذخیرهٔ: وضعیت، SHA candidate، digest درخت، digest suite، شاهد اجرا، ریسک‌های باز، کوچک‌ترین گام بعدی.

### تست‌های اجباری (هیچ skip مجاز نیست)

| # | تست | معیار |
|---|---|---|
| ۱ | دو پروسهٔ جدا هم‌زمان claim | دقیقاً یکی برنده |
| ۲ | lease منقضی + heartbeat/commit کهنه | رد شود؛ fence اکیداً بزرگ‌تر |
| ۳ | lease کهنه/لغوشده | نتواند پروسه اجرا کند یا گام بعدی بردارد |
| ۴ | پروسهٔ فرزند واقعی | PID، command، exit code، timestamps ثبت |
| ۵ | timeout و cancel | والد + نوادگان کشته، گروه پروسه مستقل خالی تأیید، kill نامطمئن ⇒ BLOCKED |
| ۶ | exit غیرصفر، خطای spawn، crash کنترلر، خطای نوشتن شاهد | هر چهار ⇒ وضعیت پایانی ناموفق، بدون ACTIVE معلق |
| ۷ | هش جعلی caller + تغییر فایل بعد از تست | رد شود؛ پذیرش شکست بخورد |
| ۸ | روی این میزبان | دیسپچ نامعتمد BLOCKED چون pids cgroup نیست |
| ۹ | redaction | کلید خصوصی، توکن GitHub/provider، bearer، JSON secret — در لاگ و خطا لو نرود |
| ۱۰ | restart از وضعیت ماندگار | اثر مبهم ⇒ اجرای دوباره ممنوع |

### اعتبارسنجی بعد از هر برش

```bash
node --test tools/continuation/status.test.mjs
node --test tests/strict-host.test.ts tests/tool-sandbox.test.ts tests/tool-executor.test.ts \
               tests/lease-fencing.test.ts tools/worker-handoff/bounded-worker.test.mjs
npm run typecheck
npm run verify
```

سپس digestها **پس از** تست بازمحاسبه شوند و بازبینی مستقل درخواست شود.

### شرایط توقف (هر یک ⇒ توقف فوری + گزارش بلاک)

strict host در دسترس نیست · یکپارچگی lock/lease مشکوک · افشای secret · kill درخت پروسه تأیید نشد · skip/شکست اجباری · قیمت/هزینه نامعلوم · بازبین مستقل نیست · candidate یا suite بعد از شاهد تغییر کرد.

---

## بخش ۴ — اقدامات فوری مالک (تنها راه رفع ۴۰۳)

1. `https://github.com/settings/installations` ⇒ اپ Arena (`Iv23lifFg4c9eT1T6hLC`) ⇒ **Configure** ⇒ *Repository access* ⇒ افزودن `Puria-Salimi-INFINITY-MEGA-SKILL-` ⇒ **Save**.
2. در Arena اتصال GitHub را **قطع و دوباره وصل** کنید (یا نشست تازه) تا توکن نصب تازه صادر شود.
3. تست پذیرش اتصال:

```bash
gh api repos/salimipuria-blip/Puria-Salimi-INFINITY-MEGA-SKILL- --jq '.full_name + " @ " + .default_branch'
```

معیار: خروجی `200` با نام مخزن (نه `403`).

**مسیر جایگزین بدون توکن:** ارسال bytes این فایل‌ها در چت ⇒ `tools/worker-handoff/workpack.json`، `tools/continuation/execution-queue.json`، `git log --oneline -5` هر دو شاخه، `git status --porcelain`، بخش `scripts` از `package.json`.

---

## بخش ۵ — جمع‌بندی وضعیت

| حوزه | وضعیت | مبنا |
|---|---|---|
| IMSPSK: تست‌ها و اسکن‌ها | **VERIFIED** (۲۰۷ + ۸ + scans 0/0) | اجرای امروز |
| IMSPSK: O-3 | **VERIFIED** (رفع + تست جهش) | PostgreSQL واقعی |
| IMSPSK: O-1، O-2، O-4، O-5، O-6 | باز | نیاز به تصمیم مالک |
| مأموریت Worker: W01 | **BLOCKED** | دسترسی ۴۰۳ |
| W02 | **BLOCKED** | کدگذار واجد شرایط نیست |
| W03 | **BLOCKED** | پیش‌نیاز W01 |
| W04 | **BLOCKED** | `strict_ready=false` |
| W05/W06 | **BLOCKED** | پیش‌نیاز W03/W04 |

**هیچ ادعای ACCEPTED، VERIFIED برای Worker، اجرای production یا کیفیت‌سنجی provider صفر-هزینه در این سند نیست.**

---

# بخش ۶ — دیباگ واقعی هرمس (همین دور)

**روش:** به‌جای خواندن کد، خود worker را با `worker.fetch()` صدا زدم و رفتار واقعی را سنجیدم؛ هر نقص با یک تست قرمز *قبل از* اصلاح اثبات شد (mutation check: کد اصلاح برگردانده شد و تست‌ها قرمز شدند).

## ۶.۱ نقص ۱ (متوسط) — دور زدن کامل سقف ورود

| | |
|---|---|
| محل | `hermes/worker.mjs` در `/api/login` |
| کد معیوب | `const ip = request.headers.get('cf-connecting-ip') \|\| ''; if (ip && env.MEMORY) { … }` |
| شاهد | با هدر: `{"401":40,"429":20}` · بدون هدر: `{"401":60}` و دور دوم هم `{"401":60}` |
| اثر | روی هر درخواستی که هدر را نداشته باشد، محدودیت per-client کلاً غیرفعال می‌شد ⇒ password spraying بی‌سقف |
| اصلاح | `\|\| 'unknown'` و `if (env.MEMORY)` — هم‌راستا با `booking.mjs` که از قبل fail-closed بود |

## ۶.۲ نقص ۲ (کم) — پاسخ 405 بدون هدرهای امنیتی

`/setup` با متد غیر POST، `Response` دستی می‌ساخت و `SECURITY_HEADERS` را جا می‌انداخت: `x-frame-options/CSP/nosniff/referrer-policy/HSTS` همه `null`. اصلاح: افزودن `...SECURITY_HEADERS`.

## ۶.۳ نقص ۳ (کم) — `/metrics` تنها مسیری که هدر امنیتی نداشت

جاروب ۲۲ مسیر/متد: فقط `/metrics` هر چهار هدر را نداشت (`200`, `text/plain`). اصلاح: هدرها اضافه شد. نکته: عمومی‌بودن `/metrics` (O-6) همچنان باز و تصمیم مالک است.

## ۶.۴ یافتهٔ ثبت‌شده ولی تغییرنکرده

مسیر ناشناخته (`GET /nope`, `POST /nope`) با کد **200** و متن «Hermes Lite is running.» پاسخ می‌دهد، نه 404. تغییرش می‌تواند مانیتورینگ مالک را بشکند ⇒ فقط پیشنهاد: 404 صریح برای مسیرهای ناشناخته.

## ۶.۵ شاهد اصلاح

| سنجه | قبل | بعد |
|---|---|---|
| `node --test` مجموعهٔ هرمس | ۲۷۵ | **۲۷۷ pass / ۰ fail** |
| `worker.test.mjs` | ۸۷ | **۸۹ pass** |
| تست جدیدِ نقص ۱ با کد قدیم | قرمز | سبز |
| تست جدیدِ نقص ۲ با کد قدیم | قرمز | سبز |
| تست هدرها با `/metrics` قدیم | قرمز | سبز |
| `node scripts/verify.mjs --jobs=hermes` | ۶ pass / ۱ skip | **۷ pass / ۰ fail / ۰ skip** |

## ۶.۶ نکتهٔ عملیاتی تکرارشونده

`git` این workspace بین دورها به `befe8d90` برمی‌گردد، در حالی که ریموت `efa04eb4` است و محتوای فایل‌ها جدید است. در این دور **دست نزدم**؛ هم‌ترازی دوباره نیاز به اجازهٔ صریح دارد (`git stash -u` + `merge --ff-only`، که محتوا از قبل برابر است).
