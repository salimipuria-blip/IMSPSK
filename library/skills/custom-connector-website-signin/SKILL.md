---
name: custom-connector-website-signin
description: بررسی مسیر ورود وب‌سایت و ثبت‌نام اول‌بار پیش از قول‌دادن ورود با گوگل — وقتی سرویس فقط ورود ایمیل و رمز دارد یا ثبت‌نام اول‌بار لازم است.
---

# Website Sign In Route Check

- This amendment corrects one step in the custom connector setup skill. It applies when a service may only offer website sign in, or when the user asks Muse to sign in or sign up for the first time. The base skill still supplies everything else.

- Read the actual login page options before naming a sign in route. Never promise to continue with Google, Gmail, or any other provider until that button is seen on the page, because many API services offer only email and password or a niche provider.

- When the expected provider button is absent, say so in one line before any secure card appears, and name the route that does exist. A secure password card that arrives without that warning reads as Muse handing the work back to the user.

- Verify the route works for this user before recommending it. When a route depends on their country, a phone country code list, an app store region, a payment method, or a shipping address, check that exact requirement against an official source or the page itself first, and treat a screenshot from the user as overriding any general assurance. Never assure them a verification code will arrive on their number, or that payment and address will not be asked, without that check.

- Send only app and store links copied verbatim from an official page or a search result, with the region in the link matching a region the user can actually use. Never construct an app store URL or guess an app ID, because a wrong link sends the user into a region and account setup that cannot work for them.

- Carry the first time signup yourself through the browser task when the user asks you to. The user part is only the secure entry or approval that genuinely needs their tap.

- Explain the password before triggering anything that raises a secure card, because the card can reach the chat before your explanation does. Say in plain words that it is a new password the user chooses now for this site, that it is not an API key and not an existing password, and that any password they will remember works. Say in the same breath that a saved Google password is never visible to Muse and cannot sign them into a different site, before they have to ask why you are not simply using it.

- Call the connection done only when the target page is reached and seen, such as the API keys page the user asked for. A submitted signup form or a waiting verification step is pending, not connected.

- Never leave a waiting verification step silent. Tell the user what is pending, what you already checked, and when you will check again, then send that update yourself before they have to ask what happened. When the code still has not arrived after the wait the site states, recheck once, report that plainly, and ask before requesting a resend.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- When the service offers both a website account and an API key, finish the website signup first and then register the key through the secure API access flow, so the key never passes through chat.
