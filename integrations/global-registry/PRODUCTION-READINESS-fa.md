# آماده‌سازی پروداکشن و اتصال سراسری به IMSPSK — ۲۹ دسامبر ۲۰۲۶

همه قابلیت‌ها سراسری و وصل به IMSPSK‌اند؛ آماده پروداکشن فقط با شاهد PASS و صفر مانع است. مرج و دیپلوی انجام نشد.
- جمع: 40
- آماده پروداکشن: 14
- گیت‌ها: {'BLOCKED': 4, 'PARTIAL': 22, 'PASS': 14}

| قابلیت | وضعیت | گیت | آماده پروداکشن | نسخه | مانع اصلی |
|---|---|---|---|---|---|
| `skill.custom-connector-website-signin` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.garbled-voice-message-recovery` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.arex-6-1` | connected | PASS | بله | 6.1 | ندارد |
| `skill.arex-3-2` | connected | PARTIAL | نه | 3.2 | اجرای واقعی هم‌شرایط دست‌کم ۲۰ وظیفه در برابر AREX 6.2، تمرین بازگشت و تصمیم مالک هنوز انجام نشده؛ پیش‌فرض پروداکشن نیست. |
| `skill.arex-6-2` | connected | PASS | بله | 6.2 | ندارد |
| `skill.large-item-by-item-audit` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.motion-design` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.opencode-codespaces-direct-access` | connected | PARTIAL | نه | 1.0.0 | چرخه واقعی خواب/بیداری Codespace، اعمال postStartCommand و ورود کاربر با پاسخ مدل اجازه جدا می‌خواهد. |
| `skill.photo-grounded-image-editing` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.publish-space-public-link` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.anymodel` | connected | PARTIAL | نه | 1.0.0 | چت واقعی اعتبار خرج می‌کند و تأیید صریح جدا می‌خواهد؛ با سقف هزینه صفر پیش‌فرض اجرا نمی‌شود. |
| `connector.apmix` | blocked | BLOCKED | نه | 1.0.0 | کلید تازه فقط از مسیر امن با اقدام مالک و تأیید جدا ثبت می‌شود. |
| `connector.cloudflare-public-link` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.github-large-audit` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.vercel-public-link` | blocked | BLOCKED | نه | 1.0.0 | دیده‌شدن تیم اقدام مالک حساب می‌خواهد؛ قطع‌ووصل دوباره راه‌حل نیست. |
| `runtime.open-design` | connected | PARTIAL | نه | 0.27.2+59e4f2ae85de | لینک Pinggy موقت و دسترسی پایدار بدون تونل اثبات نشده است. |
| `runtime.openmausbot` | connected | PARTIAL | نه | 0.1.221+2675e0924c99 | بیلد یکپارچه رسمی به‌علت سقف حافظه این ماشین پاس نشده و ماشین/CI پرحافظه‌تر می‌خواهد. |
| `runtime.qwen-ollama` | connected | PARTIAL | نه | Qwen Code 0.33.1 / Ollama 0.40.26 | مدل 1.5B برای ایجنت آزاد قابل اتکا نیست و 3B/7B RAM بیشتری می‌خواهد. |
| `tool.skillspector` | connected | PASS | بله | 2.14.0+c41a67a6e4a1 | ندارد |
| `tool.context-mode` | connected | PARTIAL | نه | 2.2.24+d1c6a98a988a | Elastic License 2.0 عرضه hosted رقیب را محدود می‌کند و فعال‌سازی همگانی ممنوع است. |
| `tool.security-audit-skill` | connected | PARTIAL | نه | commit:ff8913ca9000 | ممیزی کامل مدل‌محور هزینه‌دار است و با سقف هزینه صفر اجرا نشد. |
| `tool.claude-mem` | connected | PARTIAL | نه | 17.18.1 tested / 18.0.1 current upstream | نسخه 18.0.1 تست نشده و اجازه جدا می‌خواهد. |
| `tool.vscode` | connected | PASS | بله | 1.151.1 | ندارد |
| `project.agent-reach` | connected | PARTIAL | نه | 1.6.3+aa2aaa64a202 | لاگین کانال‌های اجتماعی کار اپراتور است و کانال‌های نیازمند لاگین خاموش‌اند. |
| `project.nextchat` | connected | PARTIAL | نه | commit:1d3dc3315129 | ۲۶ رکورد next اصلاحشان مهاجرت major می‌خواهد. |
| `project.octop` | connected | PARTIAL | نه | 1.0.3+ba107b303fd5 | setup واقعی با رمز اپراتور و پشتیبان‌گیری کار اپراتور است. |
| `project.openbot` | blocked | BLOCKED | نه | 1.4.3+1ec527b6c148 | حساب و لایسنس CopilotKit Intelligence و Docker/Kubernetes لازم است؛ با سقف هزینه صفر NO-GO. |
| `project.deer-flow` | connected | PARTIAL | نه | v2.2.0+58fc5bd5b8e6 | اجرای کامل ایجنت/فرانت‌اند و سندباکس Aio/Docker اثبات نشده است. |
| `project.freellmapi` | blocked | BLOCKED | نه | v0.16.88+d9c985f073c3 | تأیید صریح مالک برای کامیت دقیق d9c985f073c3 پیش از هر اجرا لازم است. |
| `project.freellmpool` | connected | PARTIAL | نه | 0.9.3 (v0.9.3, SHA 14e46273189c8e09d1a5322f6d5ce8ab92fe8efa) | سهمیه و نبود SLA و لاگ پرامپت نزد provider رایگان ذاتی است. |
| `project.n8n` | connected | PARTIAL | نه | 2.50.20 (npm pin; tag n8n@2.50.20, SHA 74a3726134025f8bdb3af008483b08b5b1b6e852) | بازبینی حقوقی مجوز Sustainable Use برای استفاده تجاری/ارائه به دیگران لازم است. |
| `project.openclaude` | connected | PARTIAL | نه | @twigpine/openclaude@0.40.0 (source SHA b785c09e3e5d1623eaba7fa2bd70e4423e0b5892) | کد مشتق اختصاصی Anthropic؛ بازنشر/تجاری/اتکای پروداکشنی بدون بررسی حقوقی NO-GO. |
| `project.openkilo` | connected | PARTIAL | نه | 1.0.0 (no tag; pinned HEAD SHA c665a59cdd57bab0187a5093484ae35ed5849912) | سهمیه، نبود SLA و لاگ احتمالی پرامپت نزد Kilo تضمین‌شدنی نیست؛ فقط داده غیرحساس و بهترین‌کوشش. |
| `project.openshell` | connected | PARTIAL | نه | 0.1.14 (v0.1.14, SHA 7cccb5afd881b06427c0aa0f053f8e429befd348) | Docker/Podman نیست و سندباکس اصلی openshell و گیت‌وی/مدل آن اثبات نشده است. |
| `project.t3code` | connected | PARTIAL | نه | t3@0.1.18 (npm; upstream HEAD at check cd484708b0f5e48b21d475656f858973c87a924b) | لاگین ایجنت ارائه‌دهنده تست نشده و حساب مالک می‌خواهد. |
| `skillpack.cloudflare-security-audit-skill` | connected | PARTIAL | نه | no declared version; pinned SHA ff8913ca900023b4b50b7d0db54fb9c321d7d29f | ممیزی کامل مدل‌محور هزینه دارد و با سقف هزینه صفر اجرا نشد. |
| `skillpack.jgravelle-jcodemunch-mcp` | connected | PARTIAL | نه | 1.108.572 (pinned SHA 6d3e4092d8089d2d05e045c8064c1d0a3fe7d823) | استفاده تجاری/درآمدزا بدون مجوز پولی Dual-Use NO-GO است. |
| `skillpack.mksglu-context-mode` | connected | PARTIAL | نه | 2.2.24 (pinned source SHA d1c6a98a988a8601d1140358ad02ae83493b5052) | Elastic License 2.0 عرضه hosted رقیب را محدود می‌کند؛ استفاده داخلی با بازبینی مجوز. |
| `skillpack.nvidia-skillspector` | connected | PASS | بله | 2.14.0 (pinned SHA c41a67a6e4a1832d0af964e4880f3f930863f602) | ندارد |
| `skillpack.rebelytics-one-skill-to-rule-them-all` | connected | PASS | بله | 3.16.4 (skill task-observer; pinned SHA dc737c8bc563b3752044f3192075a2a4a0c58457) | ندارد |

شاهد: `integrations/global-registry/evidence/2026-12-29.json`
