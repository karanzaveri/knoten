import json
import ssl
import certifi
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256

for service,layer in [('alkis_bezirke','bezirksgrenzen'),('postleitzahlen','postleitzahlen')]:
    url = f'https://gdi.berlin.de/services/wfs/{service}?service=WFS&version=2.0.0&request=GetFeature&typeNames={service}:{layer}&outputFormat=application/json&srsName=EPSG:4326'
    Path('data').mkdir(exist_ok=True)
    payload = urlopen(url, timeout=45, context=ssl.create_default_context(cafile=certifi.where())).read()
    features = json.loads(payload)['features']
    print(len(features), features[0]['properties'])
    version = sha256(payload).hexdigest()
    Path(f'data/{service}.json').write_text(json.dumps(dict(url=url,version=version,
        fetched=datetime.now(timezone.utc).isoformat(),features=features)),encoding='utf8')
