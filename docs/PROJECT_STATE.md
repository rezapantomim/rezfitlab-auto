# Project state — 2026-11-27

## Done
- Contract `schema/episode.schema.json`, rules `config/rules.md`, critic `config/critic.md`, settings `config/channel.json`.
- Topic bank: 27 long topics (all 100 AHA items, clustered), 100 quiz items, 30 gym Short ideas. Topic discovery in the skill.
- Writer skill `.claude/skills/rezfitlab-weekly` + tools (plan_week, stock_search, image_search, validate, enqueue, yt_auth).
- Publisher `pipeline/` + Remotion templates `render/` + workflow `.github/workflows/publish.yml` (daily 05:00 + 13:00 UTC;
  manual dry run; `file` input builds one test file without upload; skips quietly while YouTube is not connected).
- Visuals: diagrams, lists, stats, compare, exercise cards, stock clips, `image` (photo card / cutout / Turkish label arrows),
  `collage`; coach photo on thumbnails (gym poses only — grey studio head shots rejected by the owner).
- Tests: quiz Short, long video (8:05, chapters, sources), picture Short; GitHub build of the picture Short OK (3.5 min, rembg cutout works).
- Setup: public repo github.com/rezapantomim/rezfitlab-auto; Pixabay key in .env (Pexels paused new keys); Telegram bot
  @RezFitlabbot (secrets set); home/privacy pages on GitHub Pages (branch gh-pages).
- Google Cloud (moved 2026-11-26 to the channel's own account rezfitlab@gmail.com): project `rezfitlab-auto-515916`
  (YouTube Data API v3, OAuth app "Rez Fitlab Uploader" In production, Desktop client `rezfitlab-uploader` 715040955711-…);
  secret YT_TOKEN_JSON = Rez Fitlab (@rezfitlab), verified. The old project `rezfitlab-auto` (personal account) was shut down on 2026-11-26 (deleted after 2026-12-26).

- Motion redesign 2026-11-27 (owner: "too much is written, go towards motion and collages"): kinetic text (words pop in,
  marker highlight), any text visual can carry a photo (`images`, full-bleed Ken Burns / parallax), new types `icons`
  (drawn-on line icons, `render/src/Icons.tsx`) and `split` (2-photo split screen), `stat` on a photo, flying collages,
  beat transitions, captions 4 words (long). Quiz Shorts now show the next beat's visual as soon as the quiz card leaves.
  Writer rules: <= 4 words per on-screen string, <= 30 % text-only beats, a picture-driven visual every 2nd beat, a photo on
  <= 3 beats (enforced by `tools/validate.py`; the publisher runs it with `--no-style`, so style never blocks an upload).
  All 6 queued episodes (29 Nov - 3 Dec) reworked; `archive/` untouched. Before/after frames: `docs/redesign/`.
  GitHub dry runs green: S-20261129 (run 46040889859), L-20261201 (run 46041665218).

## Decisions
- **No quizzes, everything teaches (owner, 2027-01-02):** Shorts and long videos written from 2027-01-03 on. Short types `technique` (execution +
  correction, every 2nd Short), `concept` (AHA book, bank `data/quiz.json`), `gym`; long videos alternate technique guides and AHA topics.
  The validator rejects a new quiz. The quiz code stays only for old files (last quiz Short: 2027-01-03).
- **First second of every new Short = its own thumbnail (owner, 2027-01-02):** `render/src/Cover.tsx`, `short.cover_seconds`; drawn only when the
  episode has `thumb_text` (Shorts up to 2027-01-03 do not and stay as they were). The voice runs under it. The validator makes the writer fill it.
- **Shorts for Instagram (owner, 2026-12-28):** each day's YouTube Short + caption (MP4 + TXT) goes to `D:\Instagram-Automation\Accounts\reza.fitlab\<n>`,
  1 = 2026-12-28 ... 30 = 2027-01-26. `tools/instagram_export.py` builds them with the Publish workflow (dry run) and never overwrites;
  `scripts/weekly.ps1` runs it after the Sunday writer. Only write files there: the Instagram automation is a separate program, never touch it.
- **Owner rule 2026-12-24: no day without a video.** Any upload problem (API error, quota/upload limit, dead token) -> tell the owner
  at once; the owner uploads by hand. `pipeline/handoff.py`: <= 30 h before publish time (`schedule.manual_upload_hours`, default 30)
  the video, title, description, tags and thumbnail go to Telegram (> 49 MB: run artifact `manual-upload-<n>`); earlier failures only
  notify and are retried. Later runs recognise a hand-uploaded video by length (+-2 s) and never upload it twice. Also alerts: build
  failure, broken run, nothing ready for the next 24 h. Not covered: GitHub cron not starting at all.
- Decision 2026-12-08: stay at 2 long + 7 Shorts/week (owner). Scaling stays open; daily long ≈ 2.5x writing usage.
- Fully automatic, no human review; writing on the owner's PC (Claude Code), render/upload on GitHub Actions.
- Turkish, two audiences (gym-goers + instructor-exam candidates), two-layer long videos.
- Start 2 long (Tue/Sat 20:00 TRT) + 7 Shorts (daily 18:00 TRT); ramp later (see `schedule.ramp_note`). Voice tr-TR-AhmetNeural.
- AHA source files are book-derived: kept local in `data/source/` (git-ignored). Coach poses are public in the repo (owner OK).

- First week queued 2026-11-26 (Fri 27 Nov – Thu 3 Dec: 2 long + 7 Shorts). First upload OK: S-20261127 -> youtu.be/TPK6pqt-kUg.
  `.claude/settings.json` is in place (owner copied it).
- Publisher fixes 2026-11-26: expired Pixabay image links are refreshed through the API by id (secret PIXABAY_API_KEY);
  the state-save step no longer drops everything when `failed/` does not exist.

## Next
- Weekly writer registered 2026-11-26 (Task Scheduler 'RezFitlab Writer', Sundays 10:00; first run 2026-11-29).
  Check its first Telegram report: the headless run only has the allow-list in `.claude/settings.json`.
- Note: workflow_dispatch defaults to dry_run=true; pass `-f dry_run=false` for a real manual upload.

## Open issues
- GitHub cron had never fired (all runs so far manual). Moved to 05:17 / 12:43 UTC on 2026-11-27; verify the first `schedule` run.
  Owner declined a local backup trigger for now; if cron stays silent, offer it again (Task Scheduler -> `gh workflow run publish.yml -f dry_run=false`).
- Local Python 3.15: no rembg wheels (cutouts only on Actions); needs `tzdata`. Local renders: REMOTION_BROWSER = installed Chrome.
- Wikimedia needs the etiquette User-Agent (else 429). Comments can't be pinned via API. Custom thumbnails need a phone-verified channel.
