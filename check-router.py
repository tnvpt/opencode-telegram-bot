"""Read-only connectivity check; never print the API key or response bodies on errors."""
import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

key = Path('/home/tuan/.config/opencode-personal/secrets/9router-api-key').read_text().strip()
request = Request('http://127.0.0.1:20128/v1/models', headers={'Authorization': f'Bearer {key}'})
try:
    with urlopen(request, timeout=20) as response:
        payload = json.load(response)
    models = [item['id'] for item in payload.get('data', []) if isinstance(item.get('id'), str)]
    print(f'9Router authenticated: {len(models)} models')
    if '--sync-models' in sys.argv:
        config_file = Path('/home/tuan/.config/opencode-personal/opencode/opencode.json')
        config = json.loads(config_file.read_text())
        config['providers']['nine-router']['models'] = {model: {'name': model} for model in models}
        config['providers']['nine-router'].pop('discovery', None)
        config_file.write_text(json.dumps(config, indent=2) + '\n')
        print('Model catalog synchronized to personal config')
    for model in models:
        print(model)
except HTTPError as error:
    print(f'9Router HTTP status: {error.code}')
    raise SystemExit(1)
except (URLError, TimeoutError):
    print('9Router connection failed')
    raise SystemExit(1)
