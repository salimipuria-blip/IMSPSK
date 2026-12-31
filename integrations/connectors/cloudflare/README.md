# cloudflare — قابلیت سراسری IMSPSK

- شناسه: `connector.cloudflare`
- نوع: `connector`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `managed-runtime@ec57abacaf9e`
- مجوز: Managed runtime connector; IMSPSK holds adapter only, no redistribution of base text
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PASS`؛ آماده پروداکشن: `بله`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T01:15:00+03:30)

status: ok=true, status=connected؛ whoami پاسخ داد (هویت در گزارش چاپ نشد)؛ reviewed_revision اصلاحیه با هش فعلی سند پایه یکی است. اسکوپ نوشتن Pages/Workers اثبات نشده و ادعا نمی‌شود.

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json` و گزارش `evidence/prod-fix-skills-connectors-fa.md` در بسته محلی.

## موانع پروداکشن

- ندارد.

## کنترل‌های امنیتی

- اعتبارنامه فقط در خزانه امن
- بدون راز در IMSPSK عمومی
- هزینه و تغییر حساب نیازمند تأیید صریح جدا
