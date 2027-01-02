"""Plan the next publishing week: which long topics / technique ideas / AHA concepts / gym ideas go to which slot.

Usage: python tools/plan_week.py [--start YYYY-MM-DD] [--write]
Prints the plan as JSON. Slots already in queue/ or archive/ are skipped, so re-running is safe.
--write saves it to work/plan.json for the skill to follow.
"""
import argparse, datetime as dt, json
from zoneinfo import ZoneInfo
from common import ROOT, CFG, load, save

DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']


def taken():
    ids = set()
    for d in ('queue', 'archive'):
        for f in (ROOT / d).glob('*.json'):
            ids.add(f.stem)
    for e in load('data/history.json', {'episodes': []})['episodes']:
        ids.add(e['id'])
    return ids


def utc(day, hhmm, tz):
    h, m = map(int, hhmm.split(':'))
    return dt.datetime.combine(day, dt.time(h, m), tzinfo=tz).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', help='first day to plan (default: tomorrow, Istanbul time)')
    ap.add_argument('--days', type=int, help='how many days to plan (default: schedule.plan_days_ahead)')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    sc = CFG['schedule']; tz = ZoneInfo(sc['timezone'])
    start = dt.date.fromisoformat(a.start) if a.start else (dt.datetime.now(tz) + dt.timedelta(days=1)).date()
    days = a.days or int(sc.get('plan_days_ahead', 7))
    short_times = sc.get('short_times_local') or [sc.get('short_time_local', '18:00')]
    used = taken()
    count = {}                                                     # 'YYYYMMDDL' / 'YYYYMMDDS' -> episodes already made
    for i in used:
        k = i.split('-')[1] + i[0]; count[k] = count.get(k, 0) + 1
    topics = [t for t in load('data/topics.json') if t['status'] == 'todo']
    ideas = [g for g in load('data/gym_ideas.json') if g['status'] == 'todo']
    bank = {'concept': [q for q in load('data/quiz.json') if q['status'] == 'todo'],      # the AHA concepts (file name from the quiz days)
            'technique': [g for g in ideas if g.get('type') == 'technique'],
            'gym': [g for g in ideas if g.get('type') != 'technique']}
    published_longs = {t['id'] for t in load('data/topics.json') if t['status'] in ('queued', 'done')}
    made = {}                                                      # long topic -> concept Shorts already made or planned
    for q in load('data/quiz.json'):
        if q['status'] != 'todo':
            made[q['long_topic']] = made.get(q['long_topic'], 0) + 1
    plan = []
    mix = sc['short_mix']; k = len(used) % len(mix)
    for i in range(days):
        day = start + dt.timedelta(days=i); ds = day.strftime('%Y%m%d')
        if DAYS[day.weekday()] in sc['long_days'] and not count.get(ds + 'L') and topics:
            t = topics.pop(0)
            plan.append({'slot': 'L-' + ds, 'kind': 'long', 'topic_id': t['id'], 'title': t['title'], 'aha_items': t.get('aha_items', []),
                         'gym_angle': t.get('gym_angle', ''), 'brief': t.get('brief', ''), 'publish_at': utc(day, sc['long_time_local'], tz)})
            published_longs.add(t['id'])
        for slot_time in short_times[count.get(ds + 'S', 0):]:
            kind = mix[k % len(mix)]; k += 1
            if not bank[kind]:                                     # empty bank: take the fullest one, never leave a day empty
                kind = max(bank, key=lambda b: len(bank[b]))
            item = None
            if bank[kind]:
                # concepts: first the subjects with the fewest Shorts so far (variety), then those whose long video is out or planned
                item = min(bank[kind], key=lambda q: (made.get(q.get('long_topic'), 0), q.get('long_topic') not in published_longs)) \
                    if kind == 'concept' else bank[kind][0]
                bank[kind].remove(item)
                made[item.get('long_topic')] = made.get(item.get('long_topic'), 0) + 1
            if item:
                plan.append({'slot': 'S-' + ds, 'kind': 'short', 'short_type': kind, 'topic_id': item['id'],
                             'concept': item.get('concept') or item.get('idea'), 'angles': item.get('angles', []),
                             'related_long_topic': item.get('long_topic'), 'source_note': item.get('source_note', ''),
                             'publish_at': utc(day, slot_time, tz)})
    longs_per_week = len(sc['long_days'])
    out = {'week_start': start.isoformat(), 'days': days, 'items': plan,
           'warnings': [w for w in [
               f'only {len(topics)} long topics left - add new ones (skill step "Topic discovery")' if len(topics) < 2 * longs_per_week else '',
               *(f'only {len(bank[b])} {b} ideas left - add new ones (skill step "Topic discovery")' if len(bank[b]) < 8 else '' for b in bank)]
               if w]}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if a.write:
        save(ROOT / 'work/plan.json', out)


if __name__ == '__main__':
    main()
