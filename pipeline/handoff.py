"""Owner rule (2026-12-24): no day without a video. When an upload fails, the owner gets the finished video, title and
description on Telegram and uploads it by hand. The episode stays in queue/: every later run first looks on the channel for the
hand-uploaded video and only uploads it itself when it is not there, so nothing goes out twice.

State: history.json -> "handoff": {episode id: {"failed_at", "seconds", "sent"}}
"""
import datetime as dt, os, re
from . import notify
from .common import CFG

TG_LIMIT = 49 * 1024 * 1024                               # Telegram bots cannot send files over 50 MB


def _utc():
    return dt.datetime.now(dt.timezone.utc)


def when(ep):
    return dt.datetime.fromisoformat(ep['publish_at'].replace('Z', '+00:00'))


def local(ep):
    return when(ep).astimezone(dt.timezone(dt.timedelta(hours=3))).strftime('%d.%m.%Y %H:%M')


def urgent(ep):
    """Close enough to the publish time that the owner has to act now (earlier failures are retried by the next runs)."""
    return when(ep) - _utc() <= dt.timedelta(hours=CFG['schedule'].get('manual_upload_hours', 30))


def run_url():
    e = os.environ
    return f'{e["GITHUB_SERVER_URL"]}/{e["GITHUB_REPOSITORY"]}/actions/runs/{e["GITHUB_RUN_ID"]}' if e.get('GITHUB_RUN_ID') else ''


def failed(hist, ep, error, secs, final, thumb, title, desc, tags):
    """Remember the failed upload and tell the owner. Returns the line for the run report."""
    rec = hist.setdefault('handoff', {}).setdefault(ep['id'], {'failed_at': _utc().isoformat(timespec='seconds'), 'sent': False})
    rec['seconds'] = round(secs, 1)
    why = f'{type(error).__name__}: {str(error)[:300]}'
    if not urgent(ep):
        return f'❌ {ep["id"]}: آپلود نشد، اجرای بعدی دوباره تلاش می‌کند. فعلاً کاری لازم نیست.\n{why}'
    if rec['sent']:
        return f'❌ {ep["id"]}: هنوز آپلود نشده! ویدیو قبلاً برایت فرستاده شده؛ لطفاً دستی آپلودش کن ({local(ep)} ترکیه).\n{why}'
    ok = notify.send(f'🚨 Rez Fitlab: آپلود خودکار نشد، لطفاً دستی آپلود کن\n\n{ep["id"]}\nزمان انتشار: {local(ep)} (ترکیه)\nخطا: {why}\n\n'
                     '۱) ویدیوی پایین را در YouTube Studio آپلود کن\n۲) عنوان و توضیحات را از پیام‌های بعدی کپی کن (یا خودت بنویس)\n'
                     '۳) «Not made for kids» و «Altered content: Yes» را بزن\n۴) زمان انتشار را تنظیم کن\n\n'
                     'ویدیو را کوتاه یا ویرایش نکن: سیستم از روی مدت آن می‌فهمد آپلود شده و دوباره آپلودش نمی‌کند.')
    ok = notify.send(title) and ok
    for i in range(0, len(desc), 4000):
        ok = notify.send(desc[i:i + 4000]) and ok
    ok = notify.send(', '.join(tags)) and ok
    if thumb:
        ok = notify.send_file(thumb, 'Thumbnail') and ok
    if final.stat().st_size > TG_LIMIT or not notify.send_file(final, ep['id']):
        ok = notify.send(f'فایل ویدیو در تلگرام جا نشد. از بخش Artifacts این صفحه دانلودش کن (چند دقیقه دیگر آماده است):\n{run_url()}') and ok
    rec['sent'] = bool(ok)                                # not delivered -> the next run sends it again
    return f'❌ {ep["id"]}: آپلود نشد، برای آپلود دستی فرستاده شد.\n{why}'


def _seconds(iso):
    d, h, m, s = (int(x or 0) for x in re.fullmatch(r'P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?', iso).groups())
    return d * 86400 + h * 3600 + m * 60 + s


def find_manual(yt, hist, ep):
    """Video id of an upload that this pipeline does not know, made after the failure and with the same length."""
    rec = hist.get('handoff', {}).get(ep['id'])
    if not rec:
        return None
    known = {e.get('video_id') for e in hist['episodes']}
    up = yt.channels().list(part='contentDetails', mine=True).execute()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    items = yt.playlistItems().list(part='contentDetails', playlistId=up, maxResults=50).execute()['items']
    ids = [i['contentDetails']['videoId'] for i in items if i['contentDetails']['videoId'] not in known]
    if not ids:
        return None
    since = dt.datetime.fromisoformat(rec['failed_at']) - dt.timedelta(hours=1)
    for v in yt.videos().list(part='snippet,contentDetails', id=','.join(ids)).execute()['items']:
        # publishedAt of a scheduled video is its upload time until it goes public
        if dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00')) >= since \
                and abs(_seconds(v['contentDetails'].get('duration') or 'PT0S') - rec['seconds']) <= 2:
            return v['id']
    return None


def missing_day(hist, queue):
    """Warning when nothing is uploaded or queued for the next 24 h."""
    end = _utc() + dt.timedelta(hours=24)
    eps = [e for e in hist['episodes'] if e.get('publish_at')] + queue
    if any(_utc() - dt.timedelta(hours=1) <= when(e) <= end for e in eps):
        return None
    return '🚨 برای ۲۴ ساعت آینده هیچ ویدیویی آماده نیست! لطفاً یک ویدیو دستی آپلود کن یا نویسنده هفتگی را اجرا کن.'
