"""Telegram messages (free). Needs TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID; without them nothing is sent. Returns True when delivered."""
import os, sys, requests


def _post(method, timeout, data, files=None):
    tok, chat = os.environ.get('TELEGRAM_BOT_TOKEN'), os.environ.get('TELEGRAM_CHAT_ID')
    if not tok or not chat:
        return False
    try:
        r = requests.post(f'https://api.telegram.org/bot{tok}/{method}', data={'chat_id': chat, **data}, files=files, timeout=timeout)
        if r.ok:
            return True
        print('telegram failed:', r.status_code, r.text[:200], file=sys.stderr)
    except Exception as e:                                # never print e: its text contains the URL with the bot token
        print('telegram failed:', type(e).__name__, file=sys.stderr)
    return False


def send(text):
    return _post('sendMessage', 20, {'text': text[:4000]})


def send_file(path, caption=''):
    with open(path, 'rb') as f:
        return _post('sendDocument', 300, {'caption': caption[:1000]}, {'document': f})


if __name__ == '__main__':
    send(sys.stdin.read().lstrip('\ufeff') if len(sys.argv) < 2 else ' '.join(sys.argv[1:]))
