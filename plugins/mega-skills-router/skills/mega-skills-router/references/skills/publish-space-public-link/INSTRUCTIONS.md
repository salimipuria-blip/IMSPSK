---
name: publish-space-public-link
description: انتشار فضای ساخته‌شده با لینک عمومی تست‌شده برای بازشدن بیرون از Muse — وقتی کاربر لینک عمومی برای دسکتاپ یا گوشی دیگر می‌خواهد.
---

# Publish a Space With a Public Link

## Separate the three different links

- Treat a public link that opens the app, a file download link, and a collaborator invitation as three different outcomes. Deliver the one the user asked for and never present another one as its substitute.

- Ask which outcome the user needs only when the request is genuinely unclear. When the user wants to open or install the app on another device such as a Windows desktop, the outcome is a public link that opens the app there.

- Keep the in-Muse Space, a zip archive, and manual upload steps distinct from a live public link in every status report. Say plainly which of them exists and which does not yet.

## Check native Share link before promising it

- Read `~/docs/artifacts.md` and the matching platform section of `~/docs/client-surfaces.md` before describing any Share link menu or button.

- Check the Space with `artifact.status` to learn whether a link already exists, whether it shows the latest version, why publishing is blocked, and who can open it.

- Check `ui.list` for the `space.share` target before offering to open the Share link page. Open it with `ui.navigate` only when that target is actually listed, and let the user decide there.

- Never guess menu names or tap sequences for the app interface. Guide the user only from the docs for their platform or from a screenshot they sent, and let the screenshot win when it disagrees with your expectation.

- Remember that inviting collaborators shares with named people and does not create a public link. Do not send the user into that flow to get one.

- When native Share link is unavailable in this app version, say so in the same turn and move straight to the external deploy route the user approved. Do not first promise a page you have not verified exists.

- Remember that a native published copy updates only when the user syncs updates and its data never syncs. After an edit, check `artifact.status` before saying the link shows the new version.

## Deploy outside Muse when that is the chosen route

- Check the chosen host connector first with `muse.connector_search` and read its connector doc before asking the user how to sign in. A connected host may still lack a usable team, project, or scope, so verify those separately and name the exact blocker.

- Use the connector route the doc describes before falling back to a browser sign-in. Ask the user only for the secure sign in, an approval, a paid choice, or a host choice that only they can make.

- Run the first approval gated scope check promptly while the user is present, before delegating the longer build work, and tell the user the approval card is coming now. When an approval expires, say the action did not happen and offer one tap to retry instead of leaving the deploy silently stalled.

- Try disconnecting and reconnecting a host at most once for a missing scope or team, and only with the user choosing it, one host at a time so a working route stays up. When the same scope or team error returns after reconnecting, stop looping and move to the browser dashboard route or report the exact blocker.

- Name the exact sign in route in the browser assignment, such as the provider button the user expects, and pass the known account as `account_hint`. Tell the user before starting that one secure tap may be theirs, and never promise they need do nothing and then present a sign in card.

- Leave a waiting sign in card and its browser task untouched while the user decides. Updating or restarting the task interrupts the wait and can stack duplicate cards for the same login.

- Make the exported build standalone before deploying it. Remove or replace dependencies that exist only inside Muse, confirm the entry point and build command, and build or serve the export locally to catch failures before the host does.

- Check install requirements in the export when the user wants to install the app on the other device. Verify the web app manifest, icons, and service worker are present and served from the public origin.

- Read the deployment status and build events from the host when a build fails, fix the cause yourself, and redeploy. Never ask the user to fix an internal dependency or build error, and never repeat an unchanged deploy that already failed.

- Respect a firm host choice and its limits, such as exhausted credit on one host and a move to another. Do not switch hosts or start a paid plan without the user choosing it.

## Verify the link and hand it over

- Open the returned public URL as a recipient would before calling it live. Confirm the app itself loads, the main screen renders, and the core action the user cares about is reachable.

- Distinguish created, building, failed, waiting for sign-in, and live in your report. A created project or a finished in-Muse build is not proof of a live public link.

- Hand over the verified link itself in the message that says it is ready, with who can open it and whether it shows the latest version. Do not make the user ask again for a link you already have.

- When no live link exists yet, report what is done, what is blocked, and the next step you are taking. Keep working on every step that does not need the user instead of ending at the blocker.

## Use a file link only as a fallback

- Offer an archive or file link only when the user wants the files or accepts it as a temporary fallback, and follow the file hosting skill for where it goes.

- Verify the archive contents and size before sending it. When an in-app download fails, provide a direct link promptly with its expiry and who can open it, instead of resending the same broken attachment.

## Available connectors

- [Vercel](managed-runtime/connectors/vercel/CONNECTOR.md) for deploying the exported app and reading project, deployment, and build status.

- [Cloudflare](managed-runtime/connectors/cloudflare/CONNECTOR.md) for checking account access and deploying through its API when the granted scopes allow publishing.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Check native Share link and the external host in parallel when the user has approved both routes, then deliver whichever produces a verified live link first.

- Keep one canonical public link per app and update that deployment, so the address the user saved on the other device keeps working after edits.
