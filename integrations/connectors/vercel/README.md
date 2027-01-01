# vercel — قابلیت سراسری IMSPSK

- شناسه: `connector.vercel`
- نوع: `connector`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `managed-runtime@3c4033406cfb`
- مجوز: Managed runtime connector; IMSPSK holds adapter only, no redistribution of base text
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T01:15:00+03:30)

status: ok=true, status=connected؛ list_teams فقط‌خواندنی teams=[] و count=0 برگرداند؛ reviewed_revision اصلاحیه با هش فعلی سند پایه یکی است.

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json` و گزارش `evidence/prod-fix-skills-connectors-fa.md` در بسته محلی.

## موانع پروداکشن

- اتصال برقرار است اما list_teams فهرست خالی برگرداند (count=0)؛ اسکوپ تیم/پروژه برای انتشار اثبات نشده است و قطع‌ووصل دوباره راه‌حل نیست.

## کنترل‌های امنیتی

- اعتبارنامه فقط در خزانه امن
- بدون راز در IMSPSK عمومی
- هزینه و تغییر حساب نیازمند تأیید صریح جدا
