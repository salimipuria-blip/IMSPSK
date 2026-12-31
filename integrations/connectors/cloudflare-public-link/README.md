# custom.cloudflare_public_link — قابلیت سراسری IMSPSK

- شناسه: `connector.cloudflare-public-link`
- نوع: `connector`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PASS`؛ آماده پروداکشن: `بله`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T01:50:00+03:30)

Cloudflare connected و whoami فقط‌خواندنی موفق؛ اسکوپ نوشتن ادعا نمی‌شود

شاهد کامل: `integrations/global-registry/evidence/2026-12-29.json`

## موانع پروداکشن

- ندارد.

## کنترل‌های امنیتی

- اعتبارنامه فقط در خزانه امن
- بدون راز در IMSPSK عمومی
- هزینه و تغییر حساب نیازمند تأیید صریح جدا
