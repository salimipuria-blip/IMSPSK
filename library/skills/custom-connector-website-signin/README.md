# custom_connector_website_signin — قابلیت سراسری IMSPSK

- شناسه: `skill.custom-connector-website-signin`
- نوع: `skill`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست

directory exists: managed-runtime parsed keys: ['amends', 'category', 'description', 'include_in_prompt', 'name', 'skill_improvement', 'title']؛ declared='custom_connector_website_signin' registry='custom_connector_website_signin'؛ 3365 chars, 30 lines; 1 local links checked, broken=[]

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json`

## موانع پروداکشن

- اصلاحیه به اسکیل پایه custom_connector_setup وابسته است که هنوز در IMSPSK ثبت نشده است.

## کنترل‌های امنیتی

- allowlist پین‌شده
- بدون راز در رجیستری عمومی
- مصرف‌کننده فقط با شناسه و نسخه ارجاع می‌دهد
