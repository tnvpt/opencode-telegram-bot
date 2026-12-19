"""Local deployment configuration. Never print secrets or copy existing credentials."""
import os
import secrets
from pathlib import Path

os.umask(0o077)
root = Path('/home/tuan/.config/opencode-personal')
password_file = root / 'secrets/server-password'
if not password_file.exists():
    password_file.write_text(secrets.token_urlsafe(36))
password_file.chmod(0o600)
token = (root / 'secrets/telegram-bot-token').read_text().strip()
if not token or '\n' in token or '\r' in token:
    raise SystemExit('Invalid token file format')
bot_home = root / 'telegram-bot'
bot_home.mkdir(mode=0o700, exist_ok=True)
env_file = bot_home / '.env'
if env_file.exists():
    raise SystemExit('Bot config exists; refusing overwrite')
env_file.write_text('\n'.join([
    f'TELEGRAM_BOT_TOKEN={token}',
    'TELEGRAM_ALLOWED_USER_ID=8902246765',
    'TELEGRAM_FORCE_IPV4=true',
    'OPENCODE_SERVER_VERSION=v2',
    'OPENCODE_SERVER_MODE=standalone',
    'OPENCODE_API_URL=http://127.0.0.1:49375',
    'OPENCODE_SERVER_USERNAME=opencode',
    f'OPENCODE_SERVER_PASSWORD={password_file.read_text().strip()}',
    'OPENCODE_BIN_PATH=/home/tuan/project/myproject/opencode-telegram-bot/opencode-personal',
    'OPENCODE_AUTO_RESTART_ENABLED=false',
    'OPENCODE_MODEL_PROVIDER=nine-router',
    'OPENCODE_MODEL_ID=cx/gpt-6.1-sol',
    'PROJECT_FOLDERS_INCLUDE=/home/tuan/project/myproject',
    'BOT_HEALTH_PORT=0',
    'BOT_LOCALE=en',
]) + '\n')
env_file.chmod(0o600)
wrapper = Path('/home/tuan/project/myproject/opencode-telegram-bot/opencode-personal')
wrapper.write_bytes(wrapper.read_bytes().replace(b'\r\n', b'\n'))
wrapper.chmod(0o700)
print('Personal bot config created (600); server password created privately.')
