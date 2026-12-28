# آماده‌سازی پروداکشن و اتصال سراسری به IMSPSK — ۲۹ دسامبر ۲۰۲۶

همه قابلیت‌ها سراسری و وصل به IMSPSK‌اند؛ آماده پروداکشن فقط با شاهد PASS و صفر مانع است. مرج و دیپلوی انجام نشد.
- جمع: 40
- آماده پروداکشن: 18
- گیت‌ها: {'BLOCKED': 4, 'PARTIAL': 18, 'PASS': 18}

| قابلیت | وضعیت | گیت | آماده پروداکشن | نسخه | مانع اصلی |
|---|---|---|---|---|---|
| `skill.custom-connector-website-signin` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.garbled-voice-message-recovery` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.arex-6-1` | connected | PASS | بله | 6.1 | ندارد |
| `skill.arex-3-2` | connected | PARTIAL | نه | 3.2 | اجرای واقعی هم‌شرایط دست‌کم ۲۰ وظیفه واقعی در دو بازوی AREX 3.2 و 6.2 با مدل/ابزار/بودجه یکسان و ثبت هزینه/زمان واقعی، تمرین بازگشت روی وظیفه واقعی و تصمیم صریح مالک پس از جدول کامل هنوز انجام نشده؛ مدل محلی ۱٫۵B نماینده پروداکشن نیست و خودارزیابی راستی‌آزمایی مستقل نیست. |
| `skill.arex-6-2` | connected | PASS | بله | 6.2 | ندارد |
| `skill.large-item-by-item-audit` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.motion-design` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.opencode-codespaces-direct-access` | connected | PARTIAL | نه | 1.0.0 | چرخه واقعی خواب/بیداری Codespace، اعمال postStartCommand در ریپو و ورود مستقیم کاربر با پاسخ مدل در رابط خودش هنوز اثبات نشده و اجازه جدا می‌خواهد؛ شبیه‌سازی محلی جای آن را نمی‌گیرد. |
| `skill.photo-grounded-image-editing` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.publish-space-public-link` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.anymodel` | connected | PARTIAL | نه | 1.0.0 | هر درخواست چت واقعی از موجودی خرج می‌کند و تأیید صریح جدا می‌خواهد؛ با سقف هزینه صفر پیش‌فرض اجرا نمی‌شود. |
| `connector.apmix` | blocked | BLOCKED | نه | 1.0.0 | کلید ثبت‌شده فعلی قطعی نامعتبر است (401)؛ کلید تازه فقط از مسیر امن با اقدام مالک حساب و تأیید صریح جدا ثبت می‌شود، بعد همین چک فقط‌خواندنی دوباره اجرا می‌شود. |
| `connector.cloudflare-public-link` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.github-large-audit` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.vercel-public-link` | blocked | BLOCKED | نه | 1.0.0 | دیده‌شدن تیم در اتصال اقدام مالک حساب می‌خواهد و قطع‌ووصل دوباره راه‌حل نیست؛ بعد از آن همین گیت فقط‌خواندنی دوباره اجرا می‌شود. |
| `runtime.open-design` | connected | PARTIAL | نه | 0.27.2+59e4f2ae85de | لینک Pinggy موقت است و دسترسی پایدار بدون تونل اثبات نشده است. |
| `runtime.openmausbot` | connected | PARTIAL | نه | 0.1.221+2675e0924c99 | بیلد یکپارچه رسمی پاس نشده: تایپ‌چک چهار بخش جدا خروج ۰ ولی tsc سرور کامل OOM خروج ۱۳۷ در سلول ۶ گیگابایتی؛ ماشین/CI پرحافظه‌تر لازم است. |
| `runtime.qwen-ollama` | connected | PARTIAL | نه | Qwen Code 0.33.1 / Ollama 0.40.26 | مدل 1.5B برای کار ایجنتی آزاد قابل اتکا نیست و مدل 3B/7B با RAM این ماشین و کار موازی جا نمی‌شود. |
| `tool.skillspector` | connected | PASS | بله | 2.14.0+c41a67a6e4a1 | ندارد |
| `tool.context-mode` | connected | PASS | بله | 2.2.24+d1c6a98a988a | ندارد |
| `tool.security-audit-skill` | connected | PARTIAL | نه | commit:ff8913ca9000 | ممیزی کامل مدل‌محور هزینه‌دار است و با سقف هزینه صفر اجرا نمی‌شود. |
| `tool.claude-mem` | connected | PASS | بله | 17.18.1 tested / 18.0.1 current upstream | ندارد |
| `tool.vscode` | connected | PASS | بله | 1.151.1 | ندارد |
| `project.agent-reach` | connected | PARTIAL | نه | 1.6.3+aa2aaa64a202 | کانال‌های نیازمند لاگین عمداً خاموش‌اند و لاگین/شرایط استفاده هر کانال کار اپراتور است. |
| `project.nextchat` | connected | PARTIAL | نه | commit:1d3dc3315129 | ۲۶ رکورد OSV خود next 14.2.35 باقی است؛ اصلاح در Next 15.5.28/16.4.1 و مهاجرت major جدا می‌خواهد؛ تا آن زمان فقط loopback یا پشت احراز. |
| `project.octop` | connected | PARTIAL | نه | 1.0.3+ba107b303fd5 | setup واقعی با رمز اپراتور، سخت‌سازی چندکاربره و پشتیبان‌گیری دیتابیس کار اپراتور است (در خانه آزمایشی کامل اثبات شد). |
| `project.openbot` | blocked | BLOCKED | نه | 1.4.3+1ec527b6c148 | حساب و لایسنس CopilotKit Intelligence و Docker/Kubernetes لازم است؛ با سقف هزینه صفر NO-GO. |
| `project.deer-flow` | connected | PARTIAL | نه | v2.2.0+58fc5bd5b8e6 | اجرای کامل ایجنت/فرانت‌اند و provider ایزوله Aio/Docker در خود محصول اثبات نشده است؛ bwrap اثبات شد ولی یکپارچه نیست و سندباکس پیش‌فرض مرز امنیتی نیست. |
| `project.freellmapi` | blocked | BLOCKED | نه | v0.16.88+d9c985f073c3 | تأیید صریح مالک برای اجرای کامیت دقیق d9c985f073c3e71e714790113cadf7a3f830ab4f پیش از هر اجرا لازم است؛ شرایط/لاگ providerها و دسترسی از ایران UNKNOWN است. |
| `project.freellmpool` | connected | PARTIAL | نه | 0.9.3 (v0.9.3, SHA 14e46273189c8e09d1a5322f6d5ce8ab92fe8efa) | سهمیه و سقف نرخ رایگان، نبود SLA و لاگ احتمالی پرامپت نزد provider؛ داده حساس ارسال نشود. |
| `project.n8n` | connected | PARTIAL | نه | 2.50.20 (npm pin; tag n8n@2.50.20, SHA 74a3726134025f8bdb3af008483b08b5b1b6e852) | میزبان همیشه‌روشن رایگان بدون کارت برای ایران اثبات نشده است. |
| `project.openclaude` | connected | PARTIAL | نه | @twigpine/openclaude@0.40.0 (source SHA b785c09e3e5d1623eaba7fa2bd70e4423e0b5892) | کد مشتق اختصاصی Anthropic است؛ بازنشر، استفاده تجاری و اتکای پروداکشنی تا بررسی حقوقی جدا NO-GO. |
| `project.openkilo` | connected | PASS | بله | 1.0.0 (no tag; pinned HEAD SHA c665a59cdd57bab0187a5093484ae35ed5849912) | ندارد |
| `project.openshell` | connected | PARTIAL | نه | 0.1.14 (v0.1.14, SHA 7cccb5afd881b06427c0aa0f053f8e429befd348) | Docker/Podman در این VM نیست؛ سندباکس/گیت‌وی/مدل خود openshell اثبات نشده و bwrap معادل کامل آن نیست. |
| `project.t3code` | connected | PARTIAL | نه | t3@0.1.18 (npm; upstream HEAD at check cd484708b0f5e48b21d475656f858973c87a924b) | لاگین ایجنت ارائه‌دهنده تست نشده و حساب مالک می‌خواهد؛ دسترسی غیرمحلی فقط پس از احراز و جفت‌سازی. |
| `skillpack.cloudflare-security-audit-skill` | connected | PARTIAL | نه | no declared version; pinned SHA ff8913ca900023b4b50b7d0db54fb9c321d7d29f | ممیزی کامل مدل‌محور هزینه‌دار است و با سقف هزینه صفر اجرا نمی‌شود. |
| `skillpack.jgravelle-jcodemunch-mcp` | connected | PARTIAL | نه | 1.108.572 (pinned SHA 6d3e4092d8089d2d05e045c8064c1d0a3fe7d823) | استفاده تجاری/درآمدزا، از جمله برای فروشگاه فرمُد یا IMS تجاری، بدون مجوز پولی Dual-Use NO-GO است. |
| `skillpack.mksglu-context-mode` | connected | PASS | بله | 2.2.24 (pinned source SHA d1c6a98a988a8601d1140358ad02ae83493b5052) | ندارد |
| `skillpack.nvidia-skillspector` | connected | PASS | بله | 2.14.0 (pinned SHA c41a67a6e4a1832d0af964e4880f3f930863f602) | ندارد |
| `skillpack.rebelytics-one-skill-to-rule-them-all` | connected | PASS | بله | 3.16.4 (skill task-observer; pinned SHA dc737c8bc563b3752044f3192075a2a4a0c58457) | ندارد |

شاهد: `integrations/global-registry/evidence/2026-12-29.json`
