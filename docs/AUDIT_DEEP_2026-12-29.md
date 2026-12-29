# ممیزی عمیق مخزن — ۲۰۲۶-۱۲-۲۹

> **دامنه:** کل مخزن روی شاخهٔ `arena/3fdf670a-imspsk` از `befe8d90`. **روش:** اجرای واقعیِ همهٔ گیت‌های موجود (تست، doctor، هلث‌چک، سیگنال‌های drift، SBOM)، سپس بازبینی دستیِ کدِ مسیرهای حساس (احراز هویت، محدودیت نرخ، هدرهای پاسخ، پروکسی، RLS، وابستگی‌ها) و `npm audit` روی هر شش lockfile متعهدشده.
> هر یافته با **شاهدِ اجراشده** ثبت شده است؛ هیچ ادعایی بر پایهٔ خواندن کد بدون اجرا نیست و بخش ۵ صریحاً می‌گوید چه چیزی اجرا نشد.

## ۱) خلاصهٔ اجرایی

مخزن از نظر گیت‌های خودش سالم بود: ۲۰۷ تست ریشهٔ پایتون، ۶۶ تست `psk`، ۲۷۵ تست `hermes`، ۴۵ تست `fjcod`، sweep وابستگی‌ها، sync کتابخانهٔ مهارت و SBOM همه سبز بودند. **اما سه advisory تازهٔ امروز** (۲۹ دسامبر ۲۰۲۶) سه اپ را در برابر گیتِ موجودِ خودِ مخزن قرمز می‌کردند: `npm audit --audit-level=high` در job `dependencies` (`.github/workflows/security.yml`) روی `lithos`، `bison-brand-book` و `fjcod` شکست می‌خورد. این‌ها اصلاح شدند و بعد با `npm ci` واقعی و بیلد/تست همان پروژه‌ها راستی‌آزمایی شدند.

جدا از وابستگی‌ها، شش ضعف در کدِ هرمس و لیتوس پیدا و رفع شد (هدرهای امنیتی پاسخ‌ها، محدودیت نرخ ورود بر پایهٔ کلاینت، اوراکلِ نام کاربری، مقایسهٔ غیرثابت‌زمانِ کلیدها، هدرهای استقرار لیتوس، و بازکردن ریدایرکت در پروکسی). پنج یافتهٔ باز هم باقی مانده که **به مالک یا محیط استیجینگ نیاز دارد** و در بخش ۴ آمده‌اند.

| شدت | تعداد | وضعیت |
|---|---|---|
| بحرانی | ۳ (vite در سه اپ) | **رفع شد** |
| بالا | ۱ (`parse5`) | **رفع شد** |
| متوسط | ۷ | ۷ رفع شد (تریگر وایکینگ در دور دوم رفع و روی PostgreSQL واقعی تأیید شد) |
| کم | ۴ | ۲ رفع شد، ۲ باز (هش‌های تعهدشده — تصمیم مالک) |

**دور دوم (بخش ۷):** همهٔ ابزارهای ممیزی که پیش‌تر «نصب نیستند» ثبت شده بودند نصب و اجرا شدند، یک یافتهٔ تازه از گیتِ تازه‌فعال (detect-secrets) پیدا و رفع شد، و SQL وایکینگ روی یک PostgreSQL واقعی اجرا شد: باگ سقفِ پنج عضو بازتولید، رفع و با تست جهش تأیید شد.

## ۲) گیت‌هایی که واقعاً اجرا شدند

| فرمان | نتیجهٔ واقعی |
|---|---|
| `python3 -m unittest discover -s tests -p "test_*.py"` | **۲۰۷ تست — OK** |
| `npm test` در `hermes/` (پس از `npm ci --ignore-scripts`) | **۲۷۵/۲۷۵** (۸۷ تست `worker`) |
| `node --test tests/*.test.mjs` در `psk/` | **۶۶/۶۶** |
| `npm test` + `npm run build` در `lithos/` | **۱۷/۱۷** و بیلد سبز |
| `npm test` + `npm run build` در `bison-brand-book/` | **۲۴/۲۴** و بیلد سبز |
| `npm run typecheck` + `npm test` + `npm run build` در `fjcod/` | tsc پاک، **۴۵/۴۵**، بیلد سبز |
| `npm test` + `node tools/check.mjs` در `infinity-mega-skill/` | **۱۱۰/۱۱۰** و قرارداد ایستا پاک |
| `npm run check` + `npm test` در `viking-team/motion/` | typecheck پاک، **۶/۶** |
| `python3 -m unittest discover -s viking-team/tests` | **۱۵/۱۵** |
| `node --test mobile/*.test.mjs brand/viking/tests/*.test.mjs viking-team/motion/tests/*.test.mjs` | **۳۳/۳۳** |
| `bash scripts/repo_health_check.sh` | سبز |
| `python3 scripts/sync_skill_library.py --check` | ۰ فایل متفاوت |
| `python3 scripts/check_skill_links.py --check` | `unflagged: [] · findings: 0` |
| `python3 scripts/report_skill_quality.py --check` | جاری (۲٬۹۸۰ مهارت) |
| `python3 scripts/scan_third_party_skills.py --check` | جاری (۲٬۹۴۹ فایل، ۱۶۷ یافته) |
| `python3 scripts/audit/skill_provenance.py --check` | ۲٬۹۴۶/۲٬۹۴۶ هش، ۰ drift |
| `python3 mobile/build-index.py --check` | ۵٬۹۸۰ مهارت routable، ۴۳۰KB gzip |
| `python3 scripts/scan_secrets.py` | ۰ یافته |
| `npm audit --package-lock-only` روی شش lockfile | **قبل:** ۱ critical (×۳ اپ)، ۱ high، ۸ moderate — **بعد:** ۰ در هر شش اپ |

## ۳) یافته‌ها و اقدام‌های انجام‌شده

### H-1 — سه اپ با advisory بحرانیِ vite (اجرای کد از راه dev server)

* **شاهد:** `npm audit --package-lock-only` در `lithos` و `bison-brand-book` ⇒ `vite 6.4.5`, `severity: critical`, `GHSA-p4f5-76q4-ffq7` (`>=4.0.0 <6.4.6`)؛ در `fjcod` ⇒ `vite 7.3.7` (`>=7.0.0 <7.3.8`).
* **اثر:** job `dependencies` در `security.yml` با `--audit-level=high` روی همین lockfileها اجرا می‌شود، پس گیت امنیتی مخزن از امروز قرمز بود؛ علاوه بر آن dev server آسیب‌پذیر است.
* **اقدام:** `lithos` 6.4.5 → **6.4.6** (pin دقیق در `package.json` هم به‌روز شد)، `bison-brand-book` 6.4.5 → **6.4.6**، `fjcod` 7.3.7 → **7.3.8**. سپس `npm ci` واقعی و بیلد/تست هر سه اپ (جدول بخش ۲).

### H-2 — `parse5` آسیب‌پذیر در `infinity-mega-skill`

* **شاهد:** `parse5 8.0.1` از راه `jsdom 29.1.1` (وابستگی dev)، `severity: high`, `GHSA-wp8c-jm64-5g84` (`<8.1.1`).
* **اقدام:** `overrides` در `package.json` ⇒ `parse5 ^8.1.1`؛ lockfile بازتولید شد و `npm test` **۱۱۰/۱۱۰** سبز ماند.

### M-1 — `semver` (ReDoS) در سه lockfile

* **شاهد:** `fjcod` نصب `6.3.1` (از `@babel/core`)، `hermes` نصب `7.8.5` (از `sharp`)، `viking-team/motion` نصب `7.5.3`؛ `GHSA-rfgr-cjwv-66j6`.
* **اقدام:** override به `^6.3.2` (fjcod) و `^7.8.6` (hermes)؛ در motion با بامپ Remotion، `semver` خودش به `7.8.6` رسید.

### M-2 — Remotion با advisory متوسط (استودیو) در Motion Study

* **شاهد:** `remotion 4.0.540` در محدودهٔ `<=4.0.550` برای `@remotion/studio` و `@remotion/bundler`.
* **اقدام:** `remotion` و `@remotion/cli` اتمیک به **4.0.552** (همان قیدِ `tests/composition.test.mjs`: نسخهٔ cli و runtime باید یکی باشند). typecheck و تست‌ها سبز؛ `npm audit` صفر.

### M-3 — پاسخ‌های هرمس هیچ هدر امنیتی نداشتند

* **شاهد:** `page()`، `text()` و `jsonProbe()` در `hermes/worker.mjs` فقط `content-type` می‌گذاشتند؛ `/app` (اپ مالک با کلید در هدر) و `/trip` در iframe هر سایتی قابل نمایش بودند و مرورگر می‌توانست نوع پاسخ را حدس بزند.
* **اقدام:** `SECURITY_HEADERS` (`x-content-type-options: nosniff`، `referrer-policy: no-referrer`، `x-frame-options: DENY`، `content-security-policy: frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'`، `strict-transport-security`) روی همهٔ پاسخ‌های HTML/متنی/JSON و روی ۴۰۳ِ webhook. عمداً `script-src`/`style-src` و `permissions-policy: microphone=()` گذاشته نشد: اپ اسکریپت درون‌خطی دارد و دکمهٔ ویس به میکروفون نیاز دارد؛ هدری که اپ را بشکند سخت‌سازی نیست.
* **تست:** `every response carries framing, sniffing and transport headers` در `hermes/worker.test.mjs`.

### M-4 — ورودِ هرمس فقط per-account محدود بود

* **شاهد:** `auth.mjs` سقف ۸ تلاش در ۱۵ دقیقه **برای هر نام کاربری** داشت؛ یک کلاینت می‌توانست با یک رمز مشترک روی نام‌های کاربری مختلف «اسپری» کند بدون آن‌که هیچ سقفی ببیند.
* **اقدام:** پنجرهٔ ثابتِ per-client (۴۰ درخواست/۱۰ دقیقه بر پایهٔ `cf-connecting-ip`) با `consumeFixedWindow` پیش از احراز. اگر KV در دسترس نباشد **fail-open** است تا قطعیِ حافظه مالک را از اپ خودش بیرون نیندازد (برخلاف رزرو که fail-closed است).
* **تست:** `login is throttled per client, so one client cannot spray many usernames` (۴۰ تلاش ⇒ ۴۰۱، تلاش ۴۱ ⇒ ۴۲۹ با `retry-after`، آدرس دوم هنوز ۴۰۱).

### M-5 — اوراکلِ نام کاربری در فرم ورود (اختلاف زمان)

* **شاهد:** در `login()` اگر حساب وجود نداشت، `hashPassword` (PBKDF2، ۱۰۰٬۰۰۰ دور) اصلاً اجرا نمی‌شد؛ «کاربر ناموجود» به‌مراتب سریع‌تر از «رمز اشتباه» پاسخ می‌گرفت.
* **اقدام:** `verifyPassword(password, acc, derive)` همیشه یک دور PBKDF2 انجام می‌دهد (با saltِ ثابتِ مجزا وقتی حساب نیست) و `login()` از آن استفاده می‌کند.
* **تست:** `an unknown username still pays the password derivation…` با `derive` تزریقی، بدون پرداخت هزینهٔ واقعی.

### M-6 — مقایسهٔ کلیدها با `!==` در هرمس

* **شاهد:** مقایسهٔ `setupKey`، `webhookSecret`، `HEALTH_KEY` و `appKey` با `!==` انجام می‌شد (مقایسهٔ زودگذر، نشتِ پیشوند از راه زمان).
* **اقدام:** `secretEqual()` در `worker.mjs` (مقایسهٔ بایت‌به‌بایت با XOR، طول‌ها عمومی‌اند) روی هر چهار مسیر؛ تست واحد هم اضافه شد.
* **توجه:** این سخت‌سازی دفاعی است، نه اثباتِ بهره‌برداریِ عملی؛ حملهٔ زمانی روی شبکه در این مقیاس عملی نیست ولی هزینهٔ رفعش صفر بود.

### M-7 — پروکسی `infinity-mega-skill` ریدایرکت را دنبال می‌کرد

* **شاهد:** `fetch(target, { method:'POST', … })` بدون `redirect`؛ یک هاستِ allowlistشده که `302` بدهد می‌توانست درخواستِ سمتِ سرور (و کلیدِ هدرش) را به آدرس دلخواه ببرد — الگوی SSRF.
* **اقدام:** `redirect: 'error'` + تست `an upstream redirect is refused instead of followed to another host` (استاب، ۵۰۲، و آدرس مقصد هرگز در پاسخ نمی‌آید).

### L-1 — هدرهای استقرار لیتوس ناقص بود

* **شاهد:** `lithos/vercel.json` فقط `nosniff`/`referrer`/`XFO`/`permissions` داشت؛ `Strict-Transport-Security` و `Content-Security-Policy` نداشت (در حالی که `psk/vercel.json` هر دو را دارد).
* **اقدام:** HSTS، CSP (`frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'`) و COOP اضافه شد + تست `the deployment sends framing, sniffing and transport headers…` در `lithos/tests/dashboard.test.mjs`.

### L-2 — دو نشتیِ کوچک در زنجیرهٔ ابزار

* `hermes/sync-secrets.mjs` یک فایلِ موقتِ راز در ریشهٔ ریپو می‌سازد (`.secrets.tmp.json`، mode 600) که اگر build با SIGKILL بمیرد باقی می‌ماند ⇒ به `.gitignore` اضافه شد.
* `.claude/hooks/session-start.sh` با `npm install --no-package-lock` نصب می‌کرد در حالی که کامنتش می‌گفت «lockfile نداریم» — ولی `lithos/package-lock.json` متعهد است و همان نسخهٔ audited‌شدهٔ vite را پین می‌کند؛ `npm install` می‌توانست نسخه‌ای بیرون از lock نصب کند و اصلاحِ همین ممیزی را بی‌اثر کند. ⇒ `npm ci --ignore-scripts`.

## ۴) یافته‌های باز (نیازمند مالک یا استیجینگ)

| # | یافته | چرا باز ماند |
|---|---|---|
| O-1 | **هشِ رمزِ حساب‌های تیمی در Git** (`hermes/users.mjs`): PBKDF2-SHA256، ۱۰۰٬۰۰۰ دور، با salt. نشتِ مخزن ⇒ کرکِ آفلاینِ رمزهای ضعیف. | حذف/جابه‌جایی به Secrets یا KV تصمیم و اجرای مالک است (باید بدون قطع دسترسی تیم انجام شود). |
| O-2 | **هشِ شمارهٔ تلفن مدیر رزرو** (`BOOKING_PHONE_SHA256` در `hermes/booking.mjs`): شمارهٔ موبایلِ ایرانی فضای جست‌وجوی ~۱۰⁹ دارد، یعنی هش با brute-force ساده برگشت‌پذیر است. | همان: تصمیم مالک برای انتقال به secret. |
| O-3 | **تریگرِ سقفِ پنج عضوِ وایکینگ** (`viking-team/sql/viking_limit_five_active_members.sql`): در UPDATE ایمیلِ یک عضوِ فعال وقتی تیم پر است، ردیفِ خودش (با ایمیلِ قدیمی) هم شمرده می‌شود و `23514` می‌دهد ⇒ تغییر ایمیل در ظرفیت کامل خطا می‌دهد. | اصلاح SQL باید روی استیجینگ Supabase اجرا شود؛ Postgres در این محیط نیست و «تست‌نشده» تحویل داده نمی‌شود. پیشنهاد در ادامه. |
| O-4 | **احراز هویتِ سمت کلاینت در `fjcod/`**: هش رمز و دادهٔ فروش در مرورگر (`localStorage`)، بدون backend/Auth/RLS. | همان P0 ثبت‌شده در `ROADMAP.md`؛ این ممیزی تأیید می‌کند که هنوز برقرار است. |
| O-5 | **`lithos/api/buffer-sync.js`**: دنبالهٔ بازسازی‌شده با `TODO(verify)` روی کوئری Buffer و کلیدهای metric. | نیازمند پاسخ واقعی Buffer؛ تا آن زمان کد صریحاً `502 BUFFER_SHAPE_UNVERIFIED` می‌دهد (درست است). |
| O-6 | **`/metrics` هرمس عمومی است** (فقط شمارنده‌های per-isolate، بدون شناسهٔ کاربر). | پذیرفته‌شده و مستند در `docs/hermes/observability.md`؛ فقط ثبت شد. |

**پچِ پیشنهادی O-3 (اجرا نشده):**

```sql
create or replace function public.viking_enforce_five_active_members()
returns trigger language plpgsql security invoker set search_path = ''
as $$
declare active_other_members integer;
        prior_email text;
begin
  if new.active then
    perform pg_catalog.pg_advisory_xact_lock(2026, 5);
    -- The row being updated still carries its old email at this point; counting it as
    -- "someone else" made an email change fail whenever the team was full.
    if tg_op = 'UPDATE' then prior_email := old.email; end if;
    select count(*) into active_other_members
    from public.viking_team_members
    where active is true and email <> new.email and email is distinct from prior_email;
    if active_other_members >= 5 then
      raise exception 'Viking team is limited to five active members' using errcode = '23514';
    end if;
  end if;
  return new;
end;
$$;
```

## ۵) اجرا نشد و چرا (۱۴۰۵/۱۰/۰۸ — پس از دور دوم بازنویسی شد)

| مورد | وضعیت | شاهد |
|---|---|---|
| `gitleaks` (اسکن تاریخ کامل) | **بلاک** | دانلود باینری از `release-assets.githubusercontent.com` با `SSL_ERROR_SYSCALL` رد می‌شود؛ این دامنه در allowlist محیط نیست. جای‌گزین‌ها (`detect-secrets` + `scripts/scan_secrets.py` + `tests.test_secret_scan`) اجرا و سبز شدند. |
| `deno check` روی `github-admin-gateway/index.ts` | **بلاک** | همان دامنه؛ دانلود باینری Deno ممکن نشد. |
| `fjcod-e2e` (Chromium واقعی) | **بلاک** | `npx playwright install chromium` ⇒ `Download failure, code=1` (CDN پلی‌رایت در allowlist نیست). |
| قواعد رجیستریِ Semgrep (`--config auto`) | **بلاک** | `semgrep.dev` در allowlist نیست؛ قواعد پروژه (`.semgrep/rules.yml`) اجرا شد: ۰ یافته. |
| CI روی GitHub | **خارج از این محیط** | نتیجهٔ check-runها را `gh pr checks` نشان می‌دهد؛ معیار محلی `node scripts/verify.mjs` است. |
| RLS روی **Supabase واقعی** | **انجام نشد** | نیازمند پروژهٔ استیجینگ Supabase و کلید مالک؛ به‌جای آن، همان SQL روی PostgreSQL واقعی محلی اجرا و تست شد (بخش ۷٫۳). |
| ارسال واقعی تلگرام / Gemini / Cloudflare | **انجام نشد** | نیازمند رازهای واقعی؛ Worker فقط با کلیدهای جعلی و bindingهای محلی اجرا شد. |

## ۶) بازتولید

```bash
# وابستگی‌ها (قبل/بعد)
for d in lithos bison-brand-book fjcod hermes viking-team/motion infinity-mega-skill; do
  (cd "$d" && npm audit --package-lock-only); done

# گیت‌های مخزن
python3 -m unittest discover -s tests -p "test_*.py"
bash scripts/repo_health_check.sh
python3 scripts/sync_skill_library.py --check
python3 scripts/check_skill_links.py --check
python3 scripts/report_skill_quality.py --check
python3 scripts/scan_third_party_skills.py --check
python3 scripts/audit/skill_provenance.py --check
python3 mobile/build-index.py --check

# پروژه‌ها
(cd hermes && npm ci --ignore-scripts --no-audit --no-fund && npm test)
(cd lithos && npm ci && npm test && npm run build)
(cd bison-brand-book && npm ci && npm test && npm run build)
(cd fjcod && npm ci && npm run typecheck && npm test && npm run build)
(cd infinity-mega-skill && npm ci && npm test && node tools/check.mjs)
(cd viking-team/motion && npm ci --ignore-scripts && npm run check && npm test)

# SBOM (پس از هر تغییر lockfile)
node scripts/audit/make_sbom.mjs && git diff --exit-code -- docs/audit/sbom.cdx.json
```

## ۷) دور دوم — همهٔ ابزارها نصب و اجرا شدند (پاسخ به «استیجینگ» و «اجرای واقعی»)

### ۷٫۱ ابزارها: نصب واقعی، نه ادعا

`python3 -m venv .venv` و سپس `pip install semgrep bandit detect-secrets zizmor shellcheck-py pgserver pytest` (همه از PyPI).

`bash scripts/audit/run_scans.sh` قبل از این دور: **۱ failure** (بخش ۲). بعد از نصب و رفع: **`failures: 0 · skipped (tool missing): 0 · local audit clean`** با خروجی واقعی هر هفت گیت:

| گیت | نتیجه |
|---|---|
| قرارداد ممیزی (`tests.test_audit_contract`) | ۲۰/۲۰ |
| اسکن راز (`detect-secrets` با baseline) | پاک |
| Semgrep (قواعد پروژه) | ۰ یافته |
| Bandit | ۰ یافته (سه `nosec` بازبینی‌شده) |
| zizmor (persona auditor) | ۰ یافته |
| `npm audit` روی پنج lockfile | بدون high/critical |
| SBOM + provenance | بازتولید شد · ۰ drift |
| `shellcheck -S warning` روی اسکریپت‌های هرمس | exit 0 (پیش‌تر «نصب نیست» بود) |

### ۷٫۲ یافتهٔ تازه‌ای که فقط با نصب ابزار دیده شد — `detect-secrets`

* **شاهد:** `detect-secrets-hook --baseline .secrets.baseline …` با exit 1 روی هشت «Hex High Entropy String».
* **محتوا:** همه‌شان SHA کامیت/درخت بودند، نه راز: `artifacts/audit/branch-comparison.json:12,26,40,66`، `artifacts/final/IMS-RERUN-RESULTS.json:5`، `artifacts/final/IMS-STATUS.json:7`، `artifacts/quality/baseline-results.json:5`، `integrations/open-design/integration.json:6`.
* **اقدام:** همان هشت مورد با `hashed_secret` در `.secrets.baseline` به‌عنوان **بازبینی‌شده و غیرراز** ثبت شدند (`is_secret: false`)؛ خودِ فایل هم نرمال و `generated_at` تازه شد. نتیجه: hook ⇒ exit 0، و `run_scans.sh` سبز.
* عمداً `artifacts/` از اسکن **مستثنی نشد**: پوشه‌ای که اسکن نمی‌شود، جای مناسبی برای راز جاافتاده است.

### ۷٫۳ استیجینگ واقعی: همان SQL روی یک PostgreSQL واقعی

**استیجینگ یعنی** یک محیط جدا و دورانداختنی که migration، تریگر و RLS اول روی آن اجرا می‌شود، نه روی دادهٔ واقعی. Supabase استیجینگ مالک در دسترس این محیط نیست، پس همان چیز را محلی ساختم:

* `pgserver` (wheel شامل باینری PostgreSQL) یک نمونهٔ واقعی و دورانداختنی بالا می‌آورد.
* اشیای Supabase که اسکیما به آن‌ها تکیه دارد شبیه‌سازی شد: `auth.jwt()` (همان `request.jwt.claims`)، `storage.buckets`/`storage.objects` با `enable row level security`، `storage.foldername()`، و نقش‌های `authenticated`/`anon` با grantهای پیش‌فرض Supabase.
* سپس **همان فایل‌های واقعی** `viking-team/sql/*.sql` اجرا شدند.

**باگ بازتولید شد:** با SQL قبلی، `update … set email='a2@x.com'` روی تیمی که پنج عضو فعال دارد ⇒ `ERROR: Viking team is limited to five active members (23514)`. یعنی تغییر ایمیلِ یک عضو فعال در ظرفیت کامل همیشه شکست می‌خورد.

**رفع:** تریگر حالا ردیفِ در حال تغییر را با `prior_email` (فقط در `UPDATE`) از شمارش کنار می‌گذارد؛ `viking-team/tests/test_sql_staging.py` با ۸ تست واقعی:

| تست | نتیجهٔ واقعی روی PG |
|---|---|
| اسکیما اعمال و RLS روی سه جدول روشن | ✅ |
| تغییر ایمیل عضو فعال در ظرفیت کامل | ✅ (قبلاً ۲۳۵۱۴) |
| عضو ششم فعال | ✅ رد با ۲۳۵۱۴ |
| عضو غیرفعال جا می‌شود، ولی فعال‌کردنش در ظرفیت کامل رد می‌شود | ✅ |
| غیرفعال‌کردن یک نفر جا باز می‌کند | ✅ |
| RLS: عضو فعال دو رکورد می‌بیند، غریبه صفر، عضو غیرفعال صفر | ✅ |
| RLS: نوشتن در فهرست تیم فقط برای admin (و سقف پنج نفر) | ✅ |
| سیاست باکت: آپلود فقط زیر `trips/` | ✅ (زیر `secrets/` ⇒ `42501`) |

**تست جهش:** همان تست با SQL قدیمی (نسخهٔ `HEAD`) اجرا شد ⇒ `AssertionError: 'false|23514|…' != 'true|00000|ok'` — یعنی تست واقعاً همین باگ را می‌گیرد، نه یک ادعا.

**قید صادقانه:** باندل `pgserver` افزونهٔ `pgcrypto` را ندارد. اسکیما از pgcrypto فقط `gen_random_uuid()` را می‌خواهد که از PostgreSQL 13 در هسته است؛ هارنس همان یک خطِ `create extension` را با توضیح حذف می‌کند و بقیهٔ فایل دست‌نخورده اجرا می‌شود (تست هم تضمین می‌کند pgcrypto برای چیز دیگری استفاده نشده باشد).

### ۷٫۴ اجرای واقعی Worker هرمس (workerd محلی)

* `wrangler 4.151.2` + `workerd` با KV محلی و Durable Object محلی بالا آمد.
* binding `AI` در حالت remote بود و بدون `CLOUDFLARE_API_TOKEN` بالا نمی‌آمد؛ برای همین یک config موقت **بدون `[ai]`** ساخته شد (بعداً پاک شد) — هیچ چیز دیگری تغییر نکرد.
* شاهدهای زنده:
  * `GET /health` ⇒ ۲۰۰ با `x-frame-options: DENY`، `content-security-policy: frame-ancestors 'none'…`، `x-content-type-options: nosniff`، `referrer-policy: no-referrer`، HSTS.
  * `GET /app` و `GET /trip` ⇒ همان هدرها روی HTML واقعی.
  * `POST /telegram` بدون سکرت ⇒ ۴۰۳ (با هدرها) · `GET /api/me` بدون توکن ⇒ ۴۰۱.
  * **۴۰ تلاش ورود از یک IP ⇒ ۴۰×۴۰۱، تلاش ۴۱ ⇒ `429` با `Retry-After: 485`**؛ همان درخواست از IP دوم ⇒ ۴۰۱ (سقف per-client است، نه global).

### ۷٫۵ بقیهٔ پروژه‌ها که واقعاً اجرا شدند

| پروژه | فرمان | نتیجه |
|---|---|---|
| `orchestrator/` | `python -m pytest -q -ra tests` | **۲۱ passed، ۳ skipped** (آرتیفکت‌های تاریخی materialize نشده‌اند) |
| `orchestrator/` | `node --test supabase/functions/*/*.test.mjs` | **۱۴/۱۴** (گاردِ SSRF/DNS-rebinding) |
| `psk/` | `node --test tests/*.test.mjs` | **۶۶/۶۶** |
| `lithos/` | `npm ci && npm test && npm run build` | **۱۷/۱۷** + بیلد |
| `bison-brand-book/` | `npm ci && npm test && npm run build` | **۲۴/۲۴** + بیلد |
| `fjcod/` | `typecheck` + `npm test` + `npm run build` | **۴۵/۴۵** + بیلد |
| `infinity-mega-skill/` | `npm test` + `node tools/check.mjs` | **۱۱۰/۱۱۰** + قرارداد پاک |
| `viking-team/motion/` | `npm run check` + `npm test` | **۶/۶** |
| `viking-team/` | `python -m unittest discover -s tests` | **۲۳/۲۳** (۱۵ قبلی + ۸ تست PostgreSQL واقعی) |
| `hermes/` | `npm test` | **۲۷۵/۲۷۵** |
| ریشه | `python -m unittest discover -s tests -p "test_*.py"` | **۲۰۷/۲۰۷** |

### ۷٫۶ جمع‌بندی این دور

گیت‌های مخزن حالا **با ابزار واقعی و نصب‌شده** اجرا می‌شوند، نه به‌صورت skip. تنها سه چیز همچنان بلاک است و هر سه **محدودیت شبکهٔ همین محیط**‌اند (gitleaks، deno، Chromium) و یک چیز **نیازمند مالک** است (استیجینگ Supabase واقعی، که رفتار SQL آن با PostgreSQL محلی جبران شد).
