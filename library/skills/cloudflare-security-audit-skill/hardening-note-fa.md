# سخت‌سازی skillpack cloudflare-security-audit-skill

همان سورس پین‌شده `tool.security-audit-skill` است. ممیزی کامل مدل‌محور و هزینه‌دار با سقف هزینه صفر اجرا نمی‌شود؛ فقط advise و تست واحد محلی. تست‌های safe-git در این VM به‌علت پوشش hatch-git کامل پاس نمی‌شوند (۷ مورد UNKNOWN) و کانتینر/VM یکبارمصرف در دسترس نیست؛ هسته حفاظتی gitTarget پاس است. فقط allowlist پین‌شده؛ فعال‌سازی همگانی ممنوع.
