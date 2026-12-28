# opencode_codespaces_direct_access — قابلیت سراسری IMSPSK

- شناسه: `skill.opencode-codespaces-direct-access`
- نوع: `skill`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T01:15:00+03:30)

scripts/ensure-opencode.sh با سرور ساختگی: اجرای اول started+listening و HTTP 200، اجرای دوم already-listening بدون شروع دوباره؛ پورت فقط 127.0.0.1 و بدون خواندن/چاپ کلید.

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json` و گزارش `evidence/prod-fix-skills-connectors-fa.md` در بسته محلی.

## موانع پروداکشن

- اسکریپت بازیابی ایدمپوتنت و قطعه devcontainer آماده و مصنوعی تست شد، اما چرخه واقعی خواب/بیداری Codespace و ورود مستقیم کاربر هنوز اثبات نشده؛ اعمال در ریپو و تست بیداری اجازه جدا می‌خواهد.

## کنترل‌های امنیتی

- allowlist پین‌شده
- بدون راز در رجیستری عمومی
- مصرف‌کننده فقط با شناسه و نسخه ارجاع می‌دهد
