# custom.cloudflare_public_link — قابلیت سراسری IMSPSK

- شناسه: `connector.cloudflare-public-link`
- نوع: `connector`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PASS`؛ آماده پروداکشن: `بله`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T01:15:00+03:30)

کانکتور پایه اکنون آداپتور سراسری دارد و زنده فقط‌خواندنی تست شد: status=connected و whoami پاسخ داد؛ reviewed_revision با سند پایه یکی است. اسکوپ نوشتن انتشار همچنان پیش از هر انتشار جداگانه چک می‌شود و این گیت ادعای دیپلوی نیست.

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json` و گزارش `evidence/prod-fix-skills-connectors-fa.md` در بسته محلی.

## موانع پروداکشن

- ندارد.

## کنترل‌های امنیتی

- اعتبارنامه فقط در خزانه امن
- بدون راز در IMSPSK عمومی
- هزینه و تغییر حساب نیازمند تأیید صریح جدا
