"""Copy the daily Shorts to the Instagram automation: one MP4 + one TXT caption per numbered folder (1 = the Short of START, 2 = next day...).

python tools/instagram_export.py            # build and save every Short that is written but not exported yet
python tools/instagram_export.py --plan     # only show what would happen

The video is built by the "Publish" workflow in dry-run mode (same renderer as YouTube, never uploads), one at a time, and only while no
other publish run is waiting, so the daily upload is never pushed out of GitHub's queue. Existing files are never overwritten.
"""
import argparse, datetime as dt, json, re, shutil, subprocess, sys, tempfile, time, pathlib
from common import ROOT, CFG, load, save

ACCOUNT = pathlib.Path(r'D:\Instagram-Automation\Accounts\reza.fitlab')
START, SLOTS = dt.date(2026, 12, 28), 30
STATE = 'work/instagram_export.json'                      # ids already exported (the automation empties a folder after posting)


def out(*cmd, timeout=120):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf8', timeout=timeout)
    if r.returncode:
        raise RuntimeError(f'{" ".join(cmd[:4])}: {(r.stderr or r.stdout).strip()[-400:]}')
    return r.stdout


def shorts():
    """{slot: (path in the repo, episode)} from origin/main, so it works whatever the local checkout looks like."""
    out('git', 'fetch', '-q', 'origin', 'main')
    res = {}
    for p in out('git', 'ls-tree', '-r', '--name-only', 'origin/main', 'queue', 'archive').splitlines():
        m = re.fullmatch(r'(?:queue|archive)/S-(\d{8})-.+\.json', p)
        if m:
            slot = (dt.datetime.strptime(m[1], '%Y%m%d').date() - START).days + 1
            if 1 <= slot <= SLOTS:
                res[slot] = (p, json.loads(out('git', 'show', f'origin/main:{p}')))
    return dict(sorted(res.items()))


def caption(ep):
    u = ep['upload']
    d = u['description'].replace('{LONG_URL}', f"YouTube'da {CFG['channel']['name']}").replace("bu Short'ta", 'bu videoda')
    parts = [u['title'], d]
    if ep.get('sources'):
        parts.append('Kaynaklar:\n' + '\n'.join(f'• {s["title"]}' for s in ep['sources']))
    credits = {p['credit'] for s in ep['scenes'] for b in s['beats'] for p in b['visual'].get('images', []) if p.get('credit')}
    if credits:
        parts.append('Görseller:\n' + '\n'.join(f'• {c}' for c in sorted(credits)))
    parts.append(CFG['disclaimer'])
    parts.append(' '.join(h for h in u.get('hashtags', []) if h.lower() != '#shorts'))
    text = '\n\n'.join(x for x in parts if x)
    if len(text) > 2200 or '{' in text:
        raise RuntimeError('caption is too long or has an unfilled placeholder')
    return text


def idle():
    for _ in range(90):
        runs = json.loads(out('gh', 'run', 'list', '--workflow', 'publish.yml', '-L', '10', '--json', 'status'))
        if all(r['status'] == 'completed' for r in runs):
            return
        time.sleep(20)
    raise RuntimeError('publish workflow stayed busy for 30 minutes')


def build(path, tmp):
    idle()
    url = out('gh', 'workflow', 'run', 'publish.yml', '--ref', 'main', '-f', 'dry_run=true', '-f', f'file={path}')
    m = re.search(r'/runs/(\d+)', url)
    if not m:
        raise RuntimeError('gh did not return the run id')
    for _ in range(120):
        time.sleep(15)
        r = json.loads(out('gh', 'run', 'view', m[1], '--json', 'status,conclusion'))
        if r['status'] == 'completed':
            break
    if r['conclusion'] != 'success':
        raise RuntimeError(f'run {m[1]}: {r["conclusion"] or "still running"}')
    out('gh', 'run', 'download', m[1], '-D', str(tmp), timeout=600)
    return next(pathlib.Path(tmp).rglob('final.mp4'))


def probe(f):
    j = json.loads(out('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height:format=duration', '-of', 'json', str(f)))
    codecs = {s['codec_name'] for s in j['streams']}; v = next(s for s in j['streams'] if s.get('width'))
    sec = float(j['format']['duration'])
    if codecs != {'h264', 'aac'} or (v['width'], v['height']) != (1080, 1920) or not 15 <= sec <= 90:
        raise RuntimeError(f'unexpected video: {codecs} {v["width"]}x{v["height"]} {sec:.0f}s')
    return sec


def main():
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(); ap.add_argument('--plan', action='store_true'); ap.add_argument('--slots', type=int, nargs='*'); a = ap.parse_args()
    if not ACCOUNT.is_dir():
        sys.exit(f'Instagram: folder not found: {ACCOUNT}')
    state = load(STATE, {}); bad = 0; shorts_now = shorts()
    for slot in sorted(shorts_now, key=lambda n: not shorts_now[n][0].startswith('queue/')):      # queue/ first
        path, ep = shorts()[slot]                         # read again: a run may just have moved it from queue/ to archive/
        d = ACCOUNT / str(slot)
        if a.slots and slot not in a.slots:
            continue
        if ep['id'] in state or any(ACCOUNT.rglob(ep['id'] + '.*')):
            continue
        if d.is_dir() and any(d.iterdir()):
            print(f'⚠️ {slot}: folder is not empty, {ep["id"]} skipped', flush=True); bad += 1; continue
        try:
            text = caption(ep)
            if a.plan:
                print(f'--- {slot}: {path}\n{text}\n'); continue
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                video = build(path, tmp); sec = probe(video)
                d.mkdir(exist_ok=True)
                shutil.copyfile(video, d / f'{ep["id"]}.mp4')
                (d / f'{ep["id"]}.txt').write_text(text, encoding='utf8', newline='\n')      # last: a folder counts as ready only with both
            state[ep['id']] = {'slot': slot, 'saved_at': dt.datetime.now().isoformat(timespec='seconds')}; save(STATE, state)
            print(f'✅ {slot}: {ep["id"]} ({sec:.0f} s)', flush=True)
        except Exception as e:
            print(f'❌ {slot}: {ep["id"]}: {e}', flush=True); bad += 1
    print(f'Instagram: {len(state)}/{SLOTS} Shorts saved')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
