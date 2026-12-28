# custom_connector_website_signin — قابلیت سراسری IMSPSK

- شناسه: `skill.custom-connector-website-signin`
- نوع: `skill`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PASS`؛ آماده پروداکشن: `بله`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T01:15:00+03:30)

اسکیل پایه اکنون آداپتور/ثبت سراسری دارد (skill.custom-connector-setup) و reviewed_revision اصلاحیه با هش فعلی پایه یکی است (b0c54815a340…)؛ مانع وابستگی رفع شد.

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json` و گزارش `evidence/prod-fix-skills-connectors-fa.md` در بسته محلی.

## موانع پروداکشن

- ندارد.

## کنترل‌های امنیتی

- allowlist پین‌شده
- بدون راز در رجیستری عمومی
- مصرف‌کننده فقط با شناسه و نسخه ارجاع می‌دهد
