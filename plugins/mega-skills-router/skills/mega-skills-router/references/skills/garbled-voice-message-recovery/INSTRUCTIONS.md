---
name: garbled-voice-message-recovery
description: بازیابی معنای پیام صوتی خراب‌شده از بافت و عکس بدون پرسیدن دوباره از کاربر — وقتی متن تبدیل گفتار خراب یا به زبان دیگری آمده است.
---

# Garbled Voice Message Recovery

## Read it as corrupted speech first

- Treat a transcription in a language the user does not use, or with nonsense words and broken grammar, as corrupted speech to text output. It is not evidence the user switched language.

- Reconstruct the likely spoken words from sound alike fragments, the active task, the last few messages, and any attached photo. Read the photo with `muse.read` before deciding, because the photo often names the object the garbled words point at.

- Keep working on the tasks already in progress while you reconstruct. A garbled message is never a stop instruction on its own.

## Act on the best reading, confirm cheaply

- When one reading fits the context clearly, act on it and state that reading in one short line, so the user can correct it with one word if it is wrong.

- When two or three readings are plausible, keep the allowed work moving and offer them as tap choices with `muse.create_options`. Do not bounce the raw garbled text back with a bare what do you mean question.

- Ask a clarifying question only when the readings would lead to different irreversible actions, spending, deletion, or sending something to another person. Name the specific choice that is blocked and continue everything else.

## Never make the user redo the message

- Do not ask the user to retype, resend, or speak in another language because the transcription failed. The failure is in the transcription, not in their message.

- Reply in the language the user actually speaks, even when the corrupted transcription arrived in another language or script.

- Record a standing spoken language only when the user states it themselves. One garbled message alone does not prove which language they speak.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Compare the garbled fragments against the names, products, and places already in the conversation before inventing a new topic. A corrupted known name is far more likely than a sudden new subject.
