# آماده‌سازی پروداکشن و اتصال سراسری به IMSPSK — ۲۸ دسامبر ۲۰۲۶

همه ۴۰ قابلیت رجیستری سراسری با آداپتور و شاهد تست به شاخه IMSPSK وصل شدند؛ مرج و دیپلوی انجام نشد و اجازه جدا می‌خواهد.
«آماده پروداکشن» فقط وقتی بله است که شاهد PASS، نسخه پین‌شده، مجوز روشن، آداپتور ثبت‌شده، کنترل امنیتی و صفر مانع داشته باشد.

- جمع: 40
- آماده پروداکشن: 10
- گیت‌ها: {'PARTIAL': 28, 'PASS': 10, 'BLOCKED': 2}

| قابلیت | وضعیت | گیت | آماده پروداکشن | نسخه | مانع اصلی |
|---|---|---|---|---|---|
| `skill.custom-connector-website-signin` | connected | PARTIAL | نه | 1.0.0 | اصلاحیه به اسکیل پایه custom_connector_setup وابسته است که هنوز در IMSPSK ثبت نشده است. |
| `skill.garbled-voice-message-recovery` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.arex-6-1` | connected | PASS | بله | 6.1 | ندارد |
| `skill.arex-3-2` | connected | PARTIAL | نه | 3.2 | نامزد معماری است و راستی‌آزمایی تجربی آن هنوز کامل نشده است؛ پیش‌فرض پروداکشن نیست. |
| `skill.arex-6-2` | connected | PASS | بله | 6.2 | ندارد |
| `skill.large-item-by-item-audit` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.motion-design` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.opencode-codespaces-direct-access` | connected | PARTIAL | نه | 1.0.0 | پایداری پس از خواب Codespace و ورود مستقیم کاربر هنوز به‌صورت پایدار اثبات نشده است. |
| `skill.photo-grounded-image-editing` | connected | PASS | بله | 1.0.0 | ندارد |
| `skill.publish-space-public-link` | connected | PASS | بله | 1.0.0 | ندارد |
| `connector.anymodel` | connected | PARTIAL | نه | 1.0.0 | تست زنده نیازمند مصرف اعتبار/سهمیه و تأیید صریح جداست؛ موجودی جاری اثبات نشده است. |
| `connector.apmix` | connected | PARTIAL | نه | 1.0.0 | کلید فعلی نامعتبر گزارش شده و تست زنده نیازمند کلید تازه در مسیر امن و تأیید صریح جداست. |
| `connector.cloudflare-public-link` | connected | PARTIAL | نه | 1.0.0 | اصلاحیه به کانکتور پایه Cloudflare وابسته است؛ وضعیت زنده حساب در این نوبت اثبات نشد. |
| `connector.github-large-audit` | connected | PARTIAL | نه | 1.0.0 | اصلاحیه به کانکتور پایه GitHub وابسته است؛ اتصال GitHub برای IMSPSK خوانده شد، اما خود اصلاحیه سرویس مستقل نیست. |
| `connector.vercel-public-link` | connected | PARTIAL | نه | 1.0.0 | اصلاحیه به کانکتور پایه Vercel وابسته است و scope تیم پیش‌تر 403 داده بود؛ وضعیت زنده اثبات نشد. |
| `runtime.open-design` | connected | PARTIAL | نه | 0.27.2+59e4f2ae85de | لینک Pinggy موقت است و دسترسی پایدار بدون تونل هنوز اثبات نشده است. |
| `runtime.openmausbot` | connected | PARTIAL | نه | 0.1.221+2675e0924c99 | بیلد یکپارچه رسمی هنوز پاس نشده و نسخه محلی از سر شاخه اصلی عقب است. |
| `runtime.qwen-ollama` | connected | PARTIAL | نه | Qwen Code 0.33.1 / Ollama 0.40.26 | مدل 1.5B برای کار ایجنتی قابل اتکا نیست و مدل 3B/7B به‌علت RAM این ماشین BLOCKED است. |
| `tool.skillspector` | connected | PASS | بله | 2.14.0+c41a67a6e4a1 | ندارد |
| `tool.context-mode` | connected | PARTIAL | نه | 2.2.24+d1c6a98a988a | ctx_execute سندباکس امنیتی نیست و ctx_upgrade و ctx_purge باید پشت تأیید صریح بمانند. |
| `tool.security-audit-skill` | connected | PARTIAL | نه | commit:ff8913ca9000 | ممیزی کامل مدل‌محور و هزینه‌دار است و با سقف هزینه صفر اجرا نشد. |
| `tool.claude-mem` | connected | PARTIAL | نه | 17.18.1 tested / 18.0.1 current upstream | Telemetry و auto-update و نگه‌داری اسکرین‌شات پیش‌فرض روشن‌اند و باید خاموش شوند. |
| `tool.vscode` | connected | PARTIAL | نه | 1.151.1 | اجرای GUI و افزونه‌ها در این نوبت تازه اثبات نشد. |
| `project.agent-reach` | connected | PARTIAL | نه | 1.6.3+aa2aaa64a202 | تکلیف لاگین و شرایط استفاده‌ی هر کانال اجتماعی و حریم کوکی/نشست |
| `project.nextchat` | connected | PARTIAL | نه | commit:1d3dc3315129 | BYOK است و مدل رایگان داخلی ندارد؛ سقف هزینه‌ی صفر بدون provider رایگان معتبر ثابت نشده |
| `project.octop` | connected | PARTIAL | نه | 1.0.3+ba107b303fd5 | provider مدل معتبر بدون کارت و شرایط حریم آن |
| `project.openbot` | connected | PARTIAL | نه | 1.4.3+1ec527b6c148 | لایسنس Intelligence و هزینه‌ی احتمالی در تعارض با سقف هزینه‌ی صفر |
| `project.deer-flow` | connected | PARTIAL | نه | v2.2.0+58fc5bd5b8e6 | مدل معتبر بدون کارت و شرایط حریم آن |
| `project.freellmapi` | blocked | BLOCKED | نه | v0.16.88+d9c985f073c3 | تأیید صریح امنیتی برای کامیت دقیق پیش از هر اجرا |
| `project.freellmpool` | connected | PARTIAL | نه | 0.9.3 (v0.9.3, SHA 14e46273189c8e09d1a5322f6d5ce8ab92fe8efa) | چت بالادستی در این محیط اثبات نشده و بقیه ارائه‌دهنده‌ها کلید/حساب می‌خواهند |
| `project.n8n` | connected | PARTIAL | نه | 2.50.20 (npm pin; tag n8n@2.50.20, SHA 74a3726134025f8bdb3af008483b08b5b1b6e852) | مجوز Sustainable Use استفاده داخلی را پوشش می‌دهد اما عرضه سرویس میزبانی‌شده رقیب و قابلیت‌های .ee. محدود/مجوزی است؛ پیش از استفاده تجاری یا ارائه به دیگران بازبینی حقوقی لازم است |
| `project.openclaude` | connected | PARTIAL | نه | @twigpine/openclaude@0.40.0 (source SHA b785c09e3e5d1623eaba7fa2bd70e4423e0b5892) | مجوز: بخش مشتق از Claude Code اختصاصی است؛ بازنشر، استفاده تجاری و اتکای پروداکشنی بدون بررسی حقوقی NO-GO |
| `project.openkilo` | connected | PARTIAL | نه | 1.0.0 (no tag; pinned HEAD SHA c665a59cdd57bab0187a5093484ae35ed5849912) | وابستگی به گیت‌وی و مدل‌های رایگان Kilo: سهمیه، سقف نرخ، تغییر فهرست مدل‌ها و نبود SLA |
| `project.openshell` | connected | PARTIAL | نه | 0.1.14 (v0.1.14, SHA 7cccb5afd881b06427c0aa0f053f8e429befd348) | Docker/Podman در این VM نیست؛ مسیر اصلی سندباکس اثبات نشده |
| `project.t3code` | blocked | BLOCKED | نه | t3@0.1.18 (npm; upstream HEAD at check cd484708b0f5e48b21d475656f858973c87a924b) | دانلود ران‌تایم در شبکه این VM مسدود/تایم‌اوت است |
| `skillpack.cloudflare-security-audit-skill` | connected | PARTIAL | نه | no declared version; pinned SHA ff8913ca900023b4b50b7d0db54fb9c321d7d29f | ممیزی کامل مدل‌محور است و هزینه دارد؛ با سقف هزینه صفر اجرا نشد |
| `skillpack.jgravelle-jcodemunch-mcp` | connected | PARTIAL | نه | 1.108.572 (pinned SHA 6d3e4092d8089d2d05e045c8064c1d0a3fe7d823) | استفاده تجاری/درآمدزا، از جمله برای فروشگاه فرمُد یا IMS تجاری، بدون مجوز پولی NO-GO است |
| `skillpack.mksglu-context-mode` | connected | PARTIAL | نه | 2.2.24 (pinned source SHA d1c6a98a988a8601d1140358ad02ae83493b5052) | Elastic License 2.0 عرضه سرویس میزبانی‌شده رقیب را محدود می‌کند؛ استفاده داخلی با بازبینی مجوز |
| `skillpack.nvidia-skillspector` | connected | PASS | بله | 2.14.0 (pinned SHA c41a67a6e4a1832d0af964e4880f3f930863f602) | ندارد |
| `skillpack.rebelytics-one-skill-to-rule-them-all` | connected | PASS | بله | 3.16.4 (skill task-observer; pinned SHA dc737c8bc563b3752044f3192075a2a4a0c58457) | ندارد |

شاهد کامل هر مورد: `integrations/global-registry/evidence/2026-12-28.json`
