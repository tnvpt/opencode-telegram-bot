"""Verify identity and localhost authentication without printing secrets."""
import base64
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

secrets_dir = Path('/home/tuan/.config/opencode-personal/secrets')
password = (secrets_dir / 'server-password').read_text().strip()
token = (secrets_dir / 'telegram-bot-token').read_text().strip()
auth = base64.b64encode(f'opencode:{password}'.encode()).decode()
for name, url, headers in [
    ('server-no-auth', 'http://127.0.0.1:49375/api/info', {}),
    ('server-auth', 'http://127.0.0.1:49375/api/info', {'Authorization': f'Basic {auth}'}),
    ('telegram-identity', f'https://api.telegram.org/bot{token}/getMe', {}),
    ('telegram-webhook', f'https://api.telegram.org/bot{token}/getWebhookInfo', {}),
]:
    try:
        with urlopen(Request(url, headers=headers), timeout=20) as response:
            data = json.load(response)
        if name == 'telegram-identity':
            print(f"Telegram bot: @{data['result'].get('username')} id={data['result']['id']}")
        elif name == 'telegram-webhook':
            print(f"Telegram webhook present: {bool(data['result'].get('url'))}")
        elif name == 'server-auth':
            print(f"Authenticated server version: {data.get('version')}")
        else:
            print(f'{name}: unexpectedly accepted without authentication')
    except HTTPError as error:
        print(f'{name}: HTTP {error.code}')
    except (URLError, TimeoutError):
        print(f'{name}: connection failed')
