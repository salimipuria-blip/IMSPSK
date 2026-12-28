# custom.apmix — قابلیت سراسری IMSPSK

- شناسه: `connector.apmix`
- نوع: `connector`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست

directory exists: managed-runtime parsed keys: ['description', 'id', 'include_in_prompt', 'require_auth', 'title']؛ declared='custom.apmix' registry='custom.apmix'؛ 1694 chars, 51 lines; 0 local links checked, broken=[]

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json`

## موانع پروداکشن

- کلید فعلی نامعتبر گزارش شده و تست زنده نیازمند کلید تازه در مسیر امن و تأیید صریح جداست.

## کنترل‌های امنیتی

- اعتبارنامه فقط در خزانه امن
- بدون راز در IMSPSK عمومی
- هزینه و تغییر حساب نیازمند تأیید صریح جدا
