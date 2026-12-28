# opencode_codespaces_direct_access — قابلیت سراسری IMSPSK

- شناسه: `skill.opencode-codespaces-direct-access`
- نوع: `skill`
- دامنه: سراسری (`global`)؛ مالک: `imspsk-global`؛ مصرف‌کننده: همه پروژه‌ها (`*`)
- نسخه پین‌شده: `1.0.0`
- مجوز: Owner-controlled (IMSPSK global capability; no third-party redistribution grant)
- وضعیت اتصال: `connected`
- گیت پروداکشن: `PARTIAL`؛ آماده پروداکشن: `نه`

این قابلیت انحصاری هیچ پروژه‌ای نیست. هر پروژه فقط با شناسه و نسخه به آن ارجاع می‌دهد و داده و پروفایل خودش نزد خودش می‌ماند. هیچ راز یا داده مصرف‌کننده‌ای در IMSPSK عمومی نیست.

## شاهد تست

directory exists: managed-runtime parsed keys: ['category', 'description', 'include_in_prompt', 'name', 'skill_improvement', 'title']؛ declared='opencode_codespaces_direct_access' registry='opencode_codespaces_direct_access'؛ 5551 chars, 62 lines; 1 local links checked, broken=[]

شاهد کامل: `integrations/global-registry/evidence/2026-12-28.json`

## موانع پروداکشن

- پایداری پس از خواب Codespace و ورود مستقیم کاربر هنوز به‌صورت پایدار اثبات نشده است.

## کنترل‌های امنیتی

- allowlist پین‌شده
- بدون راز در رجیستری عمومی
- مصرف‌کننده فقط با شناسه و نسخه ارجاع می‌دهد
