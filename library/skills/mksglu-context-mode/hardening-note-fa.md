# سخت‌سازی skillpack context-mode

همان پروکسی allowlist آداپتور `integrations/context-mode/mcp-allowlist-proxy.mjs` الزامی است: فقط ctx_index (بدون URL و فقط زیر CTX_ALLOWED_ROOT)، ctx_search، ctx_stats، ctx_resume، ctx_doctor. ابزارهای ctx_execute/ctx_batch/ctx_upgrade/ctx_purge قفل‌اند. hook سراسری و فعال‌سازی همگانی ممنوع؛ مجوز Elastic License 2.0 و عرضه hosted رقیب محدود است.
