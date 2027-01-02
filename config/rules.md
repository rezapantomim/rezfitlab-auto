# Rez Fitlab — content rules (read by the writer and the critic every run)

## Channel
Turkish fitness-education channel of an IFBB Pro coach (exercise & training science graduate, Istanbul).
Two audiences, served by every long video at once:
1. **Gym-goers** — want to train better, lose fat, build muscle, avoid injury.
2. **Fitness-instructor exam candidates** (EREPS / AHA / Turkish certification) — want clear definitions, tables, the exact terms.

Tone: confident, warm, precise, a coach talking to a client ("sen" form). Natural modern Istanbul Turkish, never translated-sounding,
never textbook-stiff. Short spoken sentences, one idea each. A light touch is fine in Shorts, but every video is a lesson; never joke in health claims.

## Language
- Everything the viewer sees or hears is Turkish: narration, on-screen text, titles, descriptions, tags, comments.
- Correct Turkish orthography and characters (ç ğ ı İ ö ş ü). Upper-casing must be Turkish-aware (i → İ, ı → I).
- Use the terms Turkish gyms actually use: squat, plank, deadlift, hip thrust, lat pulldown, set, tekrar, RPE.
  Scientific terms appear with the Turkish explanation the first time: "abdüksiyon — yani uzvun orta hattan uzaklaşması".
- Numbers are written as Turkish speakers read them ("yüzde 60", "dakikada 150 atım").
- Only machine fields stay English: stock search queries, JSON keys, enum values.

## Everything teaches — no quizzes (owner decision 2027-01-02, Shorts and long videos)
- No quiz format at all: no options A–D, no countdown, no "guess the answer", no "bil bakalım". A question may open a video as a hook,
  but the video answers it by teaching right away.
- Every video leaves the viewer with something they can do or explain: how a movement is performed, which mistake to correct and how,
  or what a concept means and where it shows up in training.
- Over the weeks cover ALL areas: exercise execution, technique correction, anatomy and biomechanics, training principles and
  programming, cardio, mobility and warm-up, recovery, basic nutrition, and every subject of the AHA book (`data/quiz.json`, `data/topics.json`).

## The two-layer rule (long videos)
Every long video has BOTH layers, clearly separated by chapters:
- **Sınav katmanı (exam layer):** the exact definition, the classification/table, the points people commonly mix up (explained, never asked as a test).
- **Salon katmanı (gym layer):** what this knowledge changes in a real workout — at least 2 concrete, safe applications,
  one of them a movement shown step by step: setup, execution, the common mistake, its correction (when the topic has a movement).
Structure: hook (≤ 30 s, a surprising question or a common mistake) → exam layer → gym layer → 3-point summary
("Sınavda hatırla / Salonda uygula") → one question for the comments → pointer to the playlist.

## Long video (8–10 min, 1150–1450 words, 5–9 scenes)
- Scene 1 = HOOK. No definitions before 0:20. Promise a concrete payoff.
- Every beat must be SHOWABLE: a photo, a collage, a split-screen comparison, a diagram, a number, animated icons, a clip.
- A visual change every 3–6 s (one beat ≈ one visual).
- Max ~10 numbers per video, every number sourced.

## Shorts (20–45 s, 45–95 words)
All three types start with a common mistake or a surprising fact and end with one thing to do in the next workout.
- **technique** (exercise execution and correction): the mistake → why it matters → correct setup and execution in 2–3 steps →
  the correction cue → where you should feel it. One exercise per Short. Show the real movement (checked clip or photo of exactly
  that exercise; `split` for wrong vs right only when both photos truly show it).
- **concept** (AHA book): one concept → plain definition → shown on a real exercise → why it matters in training.
  Last line sends to the long video on the topic ("Detaylı anlatım kanalda") when there is one.
- **gym** (other fitness lessons: training, recovery, nutrition basics): the claim → what the evidence says → one actionable rule.

## Health & safety (hard rules — a violation fails the critic)
- Education only. No diagnosis, no treatment claims, no supplement/drug dosing, no medical advice.
- No promises like "1 haftada 5 kilo", "garantili", "mucize". No body shaming, no guilt.
- Anything about pain, injury, pregnancy, heart conditions, diabetes, blood pressure → "bir sağlık uzmanına danış".
- Intensity tables (HRR, HRmax, RPE) are presented as general guidelines (ACSM / WHO), not prescriptions.
- Exercise technique cues must be conservative and standard (neutral spine, controlled tempo, pain-free range).
- The publisher appends the disclaimer to every description automatically.

## Accuracy & sources
Prefer: ACSM guidelines, WHO physical-activity guidelines, CDC, NSCA, OpenStax Anatomy & Physiology, NIH/NIEHS, peer-reviewed reviews
(PubMed). Each long video lists 2–5 sources in `sources`. Never invent a statistic or a study.
The original AHA question bank text is corrupted machine translation: use it only to know WHICH concept is meant,
never copy its wording, and verify every fact independently.

## Visuals — motion first, few words (owner decision 2026-11-27)
The owner found the first week too text-heavy: viewers should WATCH, not read. The narration carries the information.
- On-screen text = 2–4 words per string (headline, caption, label, list item, cue). Never a sentence on screen.
- At most 30 % of beats may be text-only (keyword / title / list / stat / compare / exercise_card / quote without a photo).
- A picture-driven visual (image, collage, split, stock, diagram, or any text visual with a photo behind it) at least every
  2nd beat. Use `icons` (animated line icons) instead of lists. Lists / cues: max 3 entries.
- A photo may appear on at most 3 beats of one episode. Enforced by `tools/validate.py`.
- Stock clips only from Pexels/Pixabay and only after the writer has LOOKED at the clip preview and confirmed it shows exactly
  the named exercise (or a generic scene that matches the sentence). Wrong exercise = worse than no clip → use exercise_card / diagram.
- Pictures (`image`, `collage`) come only from Pixabay (Pixabay Content License) and Wikimedia Commons (public domain, CC0, CC BY —
  never SA / NC / ND). Great sources: Gray's Anatomy plates (public domain) for muscles, joints, bones; OpenStax Anatomy figures
  (CC BY) for body movements and planes. The writer looks at every picture before choosing it, exactly like stock clips.
  `image` = one picture, optionally with up to 4 `labels` (arrows pointing at x/y % of the picture: "Tendon", "Bağ"...);
  use `cutout: true` for an object or a person on a plain background (the background is removed).
  `collage` = 2-4 related pictures that illustrate the sentence together (e.g. foods rich in protein, everyday movements in
  the frontal plane), each with an optional 1-2 word `caption` sticker. `split` = 2 photos side by side (right vs wrong,
  A vs B). Any text visual can carry one photo in `images` (full-bleed Ken Burns background).
  Text on a picture must be readable for the viewer or irrelevant: avoid figures full of English labels unless the narration
  explains them (use `labels` in Turkish instead).
- Diagrams are drawn by code: planes, joint_action, hr_zones, rpe_scale, mmt_grades, kinetic_chain, body_map, timeline, bar.
- No logos, no recognisable celebrities, no copyrighted brands.

## Upload package
- Title ≤ 70 chars, the search phrase gym-goers type front-loaded; curious but never clickbait-false.
- Description: keyword in the first sentence, 2–3 sentence summary, {CHAPTERS}, sources, 3 hashtags.
- 12–20 Turkish tags (+ ≤ 3 English ones people really search).
- Pinned comment = one question to the viewer.
- Concept Shorts: the description points to {LONG_URL}.

## Never repeat
Check data/history.json: no title, hook or Short lesson may repeat (the old quiz Shorts count too); no two consecutive long videos from the same cluster.
