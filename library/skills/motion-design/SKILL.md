---
name: motion-design
description: موشن حرفه‌ای فارسی با تایپوگرافی جنبشی و ریتم هم‌گام با بیت برای فروشگاه و ریل — وقتی کاربر موشن، تیزر یا ریل حرفه‌ای فارسی می‌خواهد.
---

# Professional Motion Design For Farmod Store

## Global scope (IMSPSK rule)

This motion capability is **global** and registered in IMSPSK as `skill.motion-design`; it is not exclusive to Farmod or any other project. Farmod is one consumer profile (brand, palette, spelling, store rules below). Any project — Viking, FJCod, Bison, IMS, or a future one — uses the same capability by reference and supplies its own profile and data; never fork a project-exclusive copy of this skill. Registry and policy: `managed-runtime/imspsk-global/README-fa.md`.

Use this skill whenever the user asks for a motion graphic, motion design, kinetic typography, fashion film, reel, story, teaser, or video for the Farmod store (فرمُد / Farmod), or any professional motion work in Persian. Full research atlas: `managed-runtime/formode-motion-v2/motion-resources-atlas-fa.md`; machine-readable spec: `managed-runtime/formode-motion-v2/motion-spec.json`; Swishy and MotionSites pattern notes sit beside them. Read the atlas before a major build.

## Non-negotiable brand and language rules

- Reply and present in Persian. Always write «فروشگاه», never the banned synonym.
- Persian text only in Lalezar; a second Persian font only when the user explicitly names one. Latin only for Farmod and necessary English words or numbers.
- Check «فرمُد» and Farmod letter by letter before delivery. Never invent prices, sales numbers, or the text of titles the user has not provided yet («اصول سرویس‌دهی» and «دستگاه خوشبوکننده فروشگاه» stay out until their text arrives).
- Palette navy, white, gold at 60-30-10, day and night mirrored. Gold is accent only; never small gold text on white; dark navy text on gold.

## What professional means here

Motion design is content, text, voice, and image carrying one message with one rhythm. A slideshow of static scenes with fixed holds is a failure, however clean the stills look. Before building, write the reading map: each headline split into phrase beats with exactly one emphasis word, the voice sentence it lands with, the hero of the frame, and the camera move. If a still frame does not look good without movement, motion will not save it.

## Rhythm first

- Music grid drives everything. At 126 BPM one beat is 476ms and a bar is 1.905s; prefer 120 BPM for new music (beat 0.5s, bar 2s, exactly 15 frames at 30fps).
- Land on the beat: start the move 357-476ms before the target beat so the settle hits the beat. Scene cuts and jump cuts on downbeats, every 4 or 8 beats. No motionless hold longer than 2 beats; background marquee, particles, or light keep moving.
- Headline entrance 400-476ms decelerate `cubic-bezier(0.05, 0.7, 0.1, 1)`; word entrance 238-357ms; exit 200-238ms accelerate `cubic-bezier(0.3, 0, 0.8, 0.15)`; stagger about 60ms right to left. Hero word only: 119ms anticipation, land on beat, 238ms settle, overshoot at most 102-103 percent. No bounce, no back-out spring, no linear moves except continuous background.
- Reading hold: about 0.35s per word after landing, rounded to 3 beats or one bar. Text is still while read; drift under 2 percent.

## Persian kinetic typography

- Unit of motion is the word or the line, never the letter; letter splitting breaks Persian connections. No letter-spacing, no squash or stretch, no rotation, no fake italic on Persian text.
- Reveal right to left with a mask; keep numbers and Latin phrases as whole units. Preserve ZWNJ and Persian ی and ک. Leave at least 0.25em vertical room in masks so dots of پ چ ژ گ ی are never clipped.
- One reveal family per piece, two at most. One gold highlight sweep on the emphasis word per scene. Text scramble only for Latin FARMOD, never Persian.
- Lalezar is a single-weight display font: hierarchy from size and color, not weight. Captions 20-25 characters per line, at most 2 lines, 15-17 characters per second.

## Scene and fashion rules

- One hero per frame: rail, mannequin, outfit, or brand. Real store space with depth, wall, rail, floor, light, and shadow; no icon collage, no capsule people, no repeated box grid.
- One camera move per scene: slide along the rail, push through mannequin depth, slow spin of the hero item. Hard editorial cuts on the beat, no long fades.
- One distinct accent item per scene. Dark garments never sit on same-color backgrounds; use a lighter wall or gold rim light.
- Headline sits in empty frame space and never covers the product or slides under a card. Outfit layers assemble on a fixed body while a side list lights item by item for basket building, without invented prices.
- Fashion proof in every selling motion: full shot, turn, fabric close-up. Garment must move: drape, weight, turn, sheen, stitching.
- Hook in the first 3 seconds: garment in motion, core message, and the Farmod name. No static logo opening, no slow fade. Design dual-channel: complete message muted, better with Persian voice.
- Safe zone on 1080x1920: keep important text between y=288 and y=1248, sides at least 120px, right-lower corner clear for platform buttons. Center composition must survive the 4:5 feed crop.

## Sound

- Master -14 LUFS integrated, -1 dBTP ceiling. Music 12-18 dB under voice, 15-20 dB for brand name, price, and call to action. Ducking attack 150ms, release 600ms, hold 300ms.
- Whoosh 0.3-1.2s only on real movement, peak mid-move; riser 1.5-2s before the logo, cut exactly on reveal; impact exactly on the landing frame, soft and luxurious, no trailer sub-bass. Effects stay under the voice.
- Persian voice: test fa-IR-FaridNeural and fa-IR-DilaraNeural for accent; offline clearer-license option is alifthi/persian-TTS CC-BY-4.0 with attribution. Piper fa_IR voices and edge-tts commercial rights are not certain; verify before public commercial release. MMS is non-commercial and excluded. Write voice text short and spoken, numbers in words, and test that «فرمُد» is not read as «فرمود».

## Free production pipeline, no card

- Core: Remotion for vertical template and typography (free for individuals and organizations up to three people; recheck license if the official team grows), GSAP for motion preview, FFmpeg for assembly, audio, and final export.
- Helpers only: Blender for short 3D shots with no Persian text built inside it (headline added later in Remotion), Manim for geometric infographics, MoviePy for light scripts, Lottie for icons and decoration, never as the Persian text carrier.
- Footage: the store's own photos and video first, then Pexels, Pixabay, and Mixkit Free License clips only. Sound effects from Freesound CC0 or CC BY only. Log file name, source URL, license, and date for every asset beside the project.
- Paid libraries (Envato, Motion Array, Artgrid, Pond5, Epidemic Sound, Artlist, Swishy, MotionSites) are pattern study only: never download, copy file by file, or promise their output without payment and license. Rive free export and Cavalry on Linux are NO-GO for the final pipeline.

## Accessibility and acceptance gate

- Contrast 4.5:1 for text and 3:1 for large text in the worst frame. Never more than 3 flashes per second; target zero fullscreen flashes, use gentle scale pulses instead. Provide a reduced-motion version with fades and static headlines for web or in-store screens.
- Before delivery, watch the actual video and check frames of every scene: no black frame, no stray text or watermark, hook readable in the first second, message readable muted, text inside the safe zone, spelling exact, audio measured at -14 LUFS with no clipping, export 1080x1920 at high bitrate. Report honestly what is draft quality and what is publishable; never call a slideshow professional.
