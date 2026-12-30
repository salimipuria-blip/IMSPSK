---
name: opencode-codespaces-direct-access
description: دسترسی مستقیم و تست‌شده به OpenCode در GitHub Codespaces از گوشی — وقتی کاربر لینک مستقیم OpenCode خودش را می‌خواهد.
---

# Direct OpenCode Access in Codespaces

## Verify the whole path before handing over a link

- Treat a direct OpenCode link as working only when the Codespace is awake, the OpenCode server process is listening on its port, the port visibility is what the user approved, and a test prompt has just been answered inside that OpenCode.

- Check the server is still alive at handover time, not from an earlier test. A Codespace that slept or a server that stopped turns a previously good link into a dead one, so restart the server yourself when it is down and test again.

- Never send the link in the first reply to a link request before that same moment check has run. Send a short checking status instead, then the verified link, because an instant link to a slept Codespace is the failure the user keeps meeting.

- Confirm the model the web interface will open with is the model you tested. A stale default pointing at an unconfigured provider makes the first user message fail even when the server and another model are healthy.

- Fix a wrong default model on the server side where you can. Ask the user to reload or pick a model in the interface only when the fix truly needs their tap, and then give that one tap plainly.

- Keep the direct OpenCode interface distinct from any chat space or relay that reaches the same model through Muse. Never present the relay as direct OpenCode access.

## Hand over fresh, with the expiry stated

- Generate any pairing or connect link at the moment of handover and send it immediately with its expiry. When retrieval takes long enough that the link may expire before the user taps it, generate a fresh one instead of sending the stale one.

- Never guess or reconstruct a pairing link, a forwarded port address, or a Codespace address. Send only an address the running server or the Codespace page actually returned.

- Do the terminal and copy and paste work yourself through the browser task. The user's contribution is tapping the link and approving what only they can approve, not pasting commands or keys on a phone.

- Send a short status before the user has to ask when retrieval is slow, saying what is verified, what is still pending, and that no completion is claimed yet. Never promise a finish in seconds when the result depends on a remote server returning.

- Call access complete only when the user has entered through the link and the model has answered them there, or say plainly that server side checks passed and their entry is still unconfirmed. Expect the path to need re-verifying after the Codespace sleeps.

## Make access survive Codespace sleep

- Treat a waiting for connection screen in the user's screenshot as a stopped server until proven otherwise. Restart and test the server yourself instead of telling the user to refresh, because refresh cannot revive a process that sleep killed.

- Treat needing a manual restart after every wake as unfinished access, not a working link. With the user approving the repository change, add an idempotent start step to the devcontainer lifecycle that runs on each start, starts the server only when it is not already listening, and writes its output to a log inside the Codespace.

- Keep that start step inside the approved port visibility and permission configuration. It must not widen port access, grant permanent tool approval, or read a provider key from anywhere except the platform secret store.

- Claim persistence only after a wake cycle proves it, either a stop and start the user approved for the test or the next natural wake. Until then say plainly that the server is up now and survival after sleep is still unproven.

## Keep the agent configuration safe before self modifying work

- Audit the effective permissions before letting OpenCode edit or run shell commands on a project. An allow all base rule with no ask gate for edit and shell, passwordless sudo, or a config response that echoes a raw key are blockers to fix first, with the user approving the change.

- Back up the existing configuration with a timestamp before applying a safer one, then verify the new effective permissions and a test prompt afterwards. Keep edit and shell behind approval and deny destructive commands and permanent allow choices.

- Keep provider keys in the platform secret store and referenced from the environment, never typed into chat or pasted into a terminal. When a key has been exposed anywhere, tell the user to revoke it and create a fresh one, and do not record the value.

- Verify a secret exists by its name in the secret list before testing the model. A user saying it is done is a cue to check, not proof, and a missing secret explains a silent model better than retrying prompts.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [GitHub Codespaces](https://github.com/codespaces) for waking the Codespace and reading its forwarded port state. Carry the Codespace identity and the OpenCode port into `browser.browse`, and verify the server answers there before sending the user any link.

## Alternatives for better results

- When direct access is blocked, offer the relay or chat route only as a labelled temporary alternative with its difference stated, and keep working on the direct path the user asked for.
