# custom.github_large_audit — قابلیت سراسری IMSPSK

- شناسه: `connector.github-large-audit`
- نوع: `connector`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست

directory exists: managed-runtime parsed keys: ['amends', 'description', 'id', 'include_in_prompt', 'require_auth', 'skill_improvement', 'title']؛ declared='custom.github_large_audit' registry='custom.github_large_audit'؛ 722 chars, 12 lines; 1 local links checked, broken=[]

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json`

## موانع پروداکشن

- اصلاحیه به کانکتور پایه GitHub وابسته است؛ اتصال GitHub برای IMSPSK خوانده شد، اما خود اصلاحیه سرویس مستقل نیست.

## کنترل‌های امنیتی

- اعتبارنامه فقط در خزانه امن
- بدون راز در IMSPSK عمومی
- هزینه و تغییر حساب نیازمند تأیید صریح جدا
