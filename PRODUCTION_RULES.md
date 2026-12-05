# From Zero to Legend — publishing rules (from EP3 on)

- Platforms: TikTok + YouTube Shorts. Every episode must qualify for monetisation:
  - length 63–75 s (TikTok Creator Rewards needs > 60 s; Shorts allow up to 3 min).
- Every episode ends with a ~6 s end card:
  1. "YOUR VOTE DECIDES EP. N+1"
  2. Panel "DON'T MISS EP. N+1" + button tapped by Grandad's orange glove
     (TikTok: "+ FOLLOW" → "FOLLOWING"; YouTube: "SUBSCRIBE" with bell → "SUBSCRIBED")
  3. Two vote chips + "VOTE IN THE COMMENTS" + mock comment box
- Two exports per episode: `EP{N}_TikTok.mp4`, `EP{N}_YouTube_Shorts.mp4`.
- Audience: USA. Post at 22:00 Germany time (16:00 New York), or schedule 01:00–03:00 Germany for the US evening peak.
- Hashtags: #soccer #football #fromzerotolegend #pixelart #goalkeeper (Shorts: add #shorts).

## Hook (first 3.5 s) — retention target 15–20 s average watch
- Frame 0 is already action and full colour (no white flash, no grey/dim caption): e.g. the keeper frozen mid-dive, ball at the gloves, score bar 90+3'.
- Sound hit at 0.0 s; whoosh on every cut.
- A new shot every ≤0.55 s in the hook: mid-dive → snap-zoom on the rival → boot hits the ball, ball flies at the camera → 0.3 s montage of the stakes (Grandad, scouts' message, ambulance lights, hero's face).
- Hook caption fully readable on frame 0 (TikTok preview); key words take colour when spoken.
- Never reveal the outcome in the hook (no LEFT/RIGHT labels, no "wrong side" hints).

## VISUAL STYLE — from EP5 on ONLY this style (user decision)
Reference: remi_sport "De zéro à champion du monde" EP7 (85 s).
- Characters = tiny pixel sprites (~18x30 px) with a 1-px dark outline and ONE shadow tone (right side),
  scaled up 6x–24x with NEAREST. Big in frame: mid shots ~1/4–1/2 of the width, close-ups fill the frame.
  Dives/falls = the sprite rotated with NEAREST (jagged edges are part of the look).
- Backgrounds simple, bright and smooth: sky gradient, blurred tree blobs, blurred pixel crowd, striped pitch,
  clean flat interiors (white walls, checker floor, a few props). Action > clutter.
- Football ACTION most of the time: matches, saves, tackles, injuries — diagonal compositions, camera close.
- FX on every hit: glow ring, flash, speed/impact lines, red flash for injuries, slow-mo.
- Pace: new shot every 2–3 s, caption chunk every ~1 s (Poppins ExtraBold ~50 px, white with thick outline,
  key words coloured, unspoken words dim).
- Story UI as devices: score bar ("1/4 2-0"), badges ("No 7 · 16"), white speech bubbles, scan screens,
  letters/notifications, recovery bars, typing box + two choice cards with icons at the end.
- Opening: previous vote result card (1 s) → straight into drama/action.
- Ending: life choice with risk, two cards + typing box, "vote in the comments", FOLLOW / SUBSCRIBE card.
- Our anchors stay: hero green #0 + red bracelet (right wrist) + Grandad's orange gloves; Grandad bald, white
  side hair, glasses, white beard, brown cardigan, cane; Mason blond spiky, red #9; banner "EP. N · FROM ZERO TO LEGEND".

## QA (user decision, saves tokens)
- Exactly ONE reviewer agent per episode, launched only after the full render.
  It does both jobs in one pass: frame-by-frame visuals (anatomy, scale, physics, round ball, keepers on the goal line,
  caption vs picture) AND story/continuity logic. Fix everything it finds, then at most one short re-check by the same agent.
- Goals are youth-size: height ≈ 1.2 × keeper height, width ≈ 2 × goal height. Show a small keeper by making HIM smaller, never the goal bigger.
- PITCH & PLAYER RULES in STYLE_GUIDE.md are mandatory: numbers only on the back, reference pitch markings,
  players run where they look, goal formula, no stacked players — realistic positions for the situation.

## No text over characters (user rule, permanent)
- NO speech bubbles and NO name tags above characters. Dialogue appears ONLY in the captions.
- Keepers diving must land on the grass after the dive; catches = ball stays in the gloves.
- Objects passed between characters are held in their hands, never floating.

## STYLE = STYLE_GUIDE.md (user decision, permanent)
Copy the remi_sport examples in style_refs/ 1:1. Read STYLE_GUIDE.md before every episode.

## Creator feedback log
- EP9 "Proyecto Guardian" (2026-11-30): see ep9/README.md. Liked overall (+-), but the HOOK is weak (4 s static talking screen). EP10 must open with a stronger hook:
  frame 0 = the most epic action shot of the episode, full colour, sound hit at 0.0 s, a new shot every <=0.55 s,
  a direct stake/question in the caption, never reveal the outcome. Ask the creator what exactly did not work in the EP9 hook before scripting EP10.

## Channel management (from 2026-12-01, the creator handed the channel to Claude)
- YouTube @keeperzerro (channel UCM-zh3PWINaqIEnLYQu-mxA, "stories Football") is published through vidIQ:
  vidiq_video_upload (localFile) → vidiq_social_post_draft_create (YOUTUBE, public, publishAt 22:00 Europe/Berlin) →
  show the draft to the creator → vidiq_social_post_publish after their yes. Free vidIQ plan: 3 YouTube uploads a day.
- Titles: always "EP. N <emoji> <hook line> #shorts"; description = recap line + the two numbered vote options + hashtags.
- TikTok: the connected TikTok account IS @keeperzerro (display name still "FUTURAMA GANG 🔥" — the creator should rename it).
  Publishing there needs the creator's own choices for privacy / comments / music confirmation.
- YouTube state 2026-12-01: EP1–5, EP7, EP8, EP10 public; EP9 scheduled 2026-12-01 22:00 Berlin; EP6 drafted for 2026-12-02 22:00.
  EP10 and EP7 titles fixed. Views collapsed after the 25–28 Nov upload gap: post daily without gaps.

## Endings / votes (creator feedback 2026-12-01, permanent)
- EP11's ending (TELL GRANDAD / ASK THE MASK) is too dull. From EP12 on: NO soft "talk to someone" choices.
- Give viewers REAL power: the vote decides an action with a big, visible, irreversible consequence
  (who plays / who goes home / which shot / betray or protect / take a risk with the hero's place or body),
  shown on screen right away next episode. Stakes, a deadline, and both options must hurt in a different way.

## From EP13 on (creator decision 2026-12-02)
- Length 60–70 s (EP12 was 82 s — too long).
- First 3 s must make sense to a NEW viewer with no backstory: plain football stakes, e.g.
  "Lowest-rated keeper in the camp. One mistake = home." No lore words (Guardian, blocks, mask) in the first line.
- Football tone, never horror ("the mask wants blood" was wrong). Stakes = places, ratings, going home, injuries.
- Rating card change shown every episode; cover text = the rating jump (e.g. "59 → 74").
- TikTok caption = hook line + question + hashtags (never hashtags only); pin "1️⃣ … / 2️⃣ …"; reply to the first 10 comments.
- Voice via vidIQ (George JBFqnCBsd6RMkjVDRZzb) when ElevenLabs credits run out; tighten pauses + atempo ≈1.15.

## Music (creator decision 2026-12-02 — replaces "NO MUSIC")
- Claude may choose and add background music when it helps (EP13 on, all platforms).
- Original royalty-free tracks only (e.g. generated with vidiq_generate_music, instrumental, length = episode),
  mixed low under the voice (about −18 to −22 dB under the narration), ducked further on key lines, silent on the quietest beats.
- Schedule 2026-12-03: EP13 → TikTok 2026-12-04 22:00 Berlin (scheduled in vidIQ), YouTube 2026-12-05 22:00 (LathNYxELdY, private until then).
- Schedule 2026-12-04: EP14 → TikTok + YouTube (YvQhSed-15w) public 2026-12-04 22:00 Berlin. EP13 YouTube (LathNYxELdY) made public early, 2026-12-04 22:36, to keep the order. Vote: SHOOT / PASS.
- Rule: before scheduling an episode on YouTube, check the previous episode is already public (or goes public first).
  vidIQ account is now kurim3712@… (connected: YouTube @keeperzerro + TikTok @keeperzerro "keeperzero"). Voice/music downloads from vidIQ work.

## No secrets (creator decision 2026-12-04, permanent)
- Show the creator the FULL script and story outcomes before building. Nothing is hidden from the creator.
- Schedule 2026-12-05: EP15 → TikTok + YouTube published immediately (21:30 Berlin) via vidIQ at the creator's request. Vote: EGO / TEAM.
