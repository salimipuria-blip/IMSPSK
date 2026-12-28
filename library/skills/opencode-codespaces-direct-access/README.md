# opencode_codespaces_direct_access — قابلیت سراسری IMSPSK

- شناسه: `skill.opencode-codespaces-direct-access`
- نوع: `skill`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست (2026-12-29T02:59:00+03:30)

ensure-opencode سخت‌سازی شد و شبیه‌سازی خواب/بیداری ۱۹/۱۹ پاس شد

شاهد کامل: `integrations/global-registry/evidence/2026-12-29.json`

## موانع پروداکشن

- چرخه واقعی خواب/بیداری Codespace، اعمال postStartCommand و ورود کاربر با پاسخ مدل اجازه جدا می‌خواهد.

## کنترل‌های امنیتی

- allowlist پین‌شده
- بدون راز در رجیستری عمومی
- مصرف‌کننده فقط با شناسه و نسخه ارجاع می‌دهد
