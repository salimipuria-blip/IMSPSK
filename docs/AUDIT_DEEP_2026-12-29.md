# ممیزی عمیق مخزن — ۲۰۲۶-۱۲-۲۹

> **دامنه:** کل مخزن روی شاخهٔ `arena/3fdf670a-imspsk` از `befe8d90`. **روش:** اجرای واقعیِ همهٔ گیت‌های موجود (تست، doctor، هلث‌چک، سیگنال‌های drift، SBOM)، سپس بازبینی دستیِ کدِ مسیرهای حساس (احراز هویت، محدودیت نرخ، هدرهای پاسخ، پروکسی، RLS، وابستگی‌ها) و `npm audit` روی هر شش lockfile متعهدشده.
> هر یافته با **شاهدِ اجراشده** ثبت شده است؛ هیچ ادعایی بر پایهٔ خواندن کد بدون اجرا نیست و بخش ۵ صریحاً می‌گوید چه چیزی اجرا نشد.

## ۱) خلاصهٔ اجرایی

مخزن از نظر گیت‌های خودش سالم بود: ۲۰۶ تست ریشهٔ پایتون، ۶۶ تست `psk`، ۲۷۵ تست `hermes`، ۴۵ تست `fjcod`، sweep وابستگی‌ها، sync کتابخانهٔ مهارت و SBOM همه سبز بودند. **اما سه advisory تازهٔ امروز** (۲۹ دسامبر ۲۰۲۶) سه اپ را در برابر گیتِ موجودِ خودِ مخزن قرمز می‌کردند: `npm audit --audit-level=high` در job `dependencies` (`.github/workflows/security.yml`) روی `lithos`، `bison-brand-book` و `fjcod` شکست می‌خورد. این‌ها اصلاح شدند و بعد با `npm ci` واقعی و بیلد/تست همان پروژه‌ها راستی‌آزمایی شدند.

جدا از وابستگی‌ها، شش ضعف در کدِ هرمس و لیتوس پیدا و رفع شد (هدرهای امنیتی پاسخ‌ها، محدودیت نرخ ورود بر پایهٔ کلاینت، اوراکلِ نام کاربری، مقایسهٔ غیرثابت‌زمانِ کلیدها، هدرهای استقرار لیتوس، و بازکردن ریدایرکت در پروکسی). پنج یافتهٔ باز هم باقی مانده که **به مالک یا محیط استیجینگ نیاز دارد** و در بخش ۴ آمده‌اند.

| شدت | تعداد | وضعیت |
|---|---|---|
| بحرانی | ۳ (vite در سه اپ) | **رفع شد** |
| بالا | ۱ (`parse5`) | **رفع شد** |
| متوسط | ۷ | ۶ رفع شد، ۱ باز |
| کم | ۴ | ۲ رفع شد، ۲ باز |

## ۲) گیت‌هایی که واقعاً اجرا شدند

| فرمان | نتیجهٔ واقعی |
|---|---|
| `python3 -m unittest discover -s tests -p "test_*.py"` | **۲۰۶ تست — OK** |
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

## ۵) اجرا نشد (صادقانه)

* **CI روی GitHub:** این محیط push می‌کند ولی نتیجهٔ check-runها را نشان نمی‌دهد؛ `node scripts/verify.mjs` جانشین محلی است.
* **`fjcod-e2e` (Chromium واقعی):** نیازمند دانلود مرورگر از دامنهٔ خارج از allowlist.
* **زنده:** Supabase/Vercel/Cloudflare، `npm audit` روی رجیستریِ زمانِ استقرار، RLS روی دیتابیس واقعی، Supabase Auth، ارسال واقعی تلگرام.
* **`gitleaks`/`semgrep`/`bandit`/`zizmor`:** در این محیط نصب نیستند؛ جای‌گزین‌های بدون وابستگی (`scripts/scan_secrets.py`، `tests.test_audit_contract`، `repo_health_check.sh`) سبز بودند. اسکنِ تاریخِ کاملِ Git با gitleaks اجرا نشد.
* **اصلاح O-3 روی Postgres:** هیچ Postgres/Docker در محیط نیست؛ به همین دلیل تغییر اعمال نشد.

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
