---
name: photo-grounded-image-editing
description: ویرایش عکس کاربر با متن دقیق و جای درست المان‌ها بر اساس خود عکس — وقتی کاربر پوستر یا پس‌زمینه با متن دقیق برند روی عکس خودش می‌خواهد.
---

# Photo Grounded Image Editing With Exact Text

## Read the user's photo before generating anything

- Open the photo the user sent with `muse.read` and map what is actually in it before you generate or edit. Name the zones you will change and the zones that must stay untouched, such as empty surfaces, stands and bases, signs, and people.

- Take trade terms from the photo and the user's words together, not from the most common meaning. When a term could mean a surface covering or the goods placed on that surface, settle it from the photo or ask one short question before generating several images on a wrong reading.

- Place suggested objects only in the zones the user named. Goods suggested for an empty display surface go on that empty surface, never on top of stands, bases, or fixtures that already hold something.

- Keep the natural shape and material of an approved image. A smaller, cleaner, or more polished regeneration that changes its character is a different image, not an improvement.

## Get exact text exactly right

- Write the required string down letter by letter before generating, including its Latin form when the brand has one, and count the repeated strokes or teeth in scripts where one extra stroke changes the word.

- Prefer deterministic text rendering over a generative image model when the exact spelling is the point. Composite the text with a real font onto the artwork, or reuse the user's logo artwork unchanged, instead of asking a model to redraw lettering it keeps getting wrong.

- Keep hands, tools, and props behind or beside the text when the scene shows the text being made. Nothing may cover part of a letter, and the full string must read at a glance.

- Leave margin around the text and the subject so no edge crop cuts a letter or the subject. Check the result at the size and crop where it will actually be used, such as a phone background or an app header, not only at full size.

## Verify before sending, and preserve what was approved

- Open every generated or edited result with `muse.read` and compare it against the required string, the zone map, and the crop before you send it. A result with a wrong letter, a covered letter, or an object in the wrong zone is not sent as a draft for the user to catch.

- Change one thing per revision when the user corrects a detail. Regenerating the whole image for a small correction usually breaks something that was already right.

- Keep the exact file the user approved and reuse it unchanged wherever it goes next, such as a background on two deployments. When a later edit is rejected, revert to that approved file instead of generating another variant.

- Say which version is now in use and where, and verify it in place after publishing. Approval of an image in chat is not proof that the live surface shows that same file.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Show one verified result with the exact text and placement right, then offer variants. Several unverified variants multiply the same spelling and placement errors.

- When the user sends a reference photo of the style they mean, match that reference layout first and only then vary colors or contents.
