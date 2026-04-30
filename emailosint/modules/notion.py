from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def notion(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json', 'Origin': 'https://www.notion.so', 'Referer': 'https://www.notion.so/login'}
    try:
        r = await client.post('https://www.notion.so/api/v3/getUserAnalyticsSettings', json={'email': email, 'platform': 'web'}, headers=headers)
    except Exception as exc:
        out.append(make_result('notion', 'notion.so', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('notion', 'notion.so', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('isCanvasaUser') or data.get('user_id') or data.get('userId'):
        out.append(make_result('notion', 'notion.so', exists=True))
    elif r.status_code == 200:
        out.append(make_result('notion', 'notion.so', exists=False))
    else:
        out.append(make_result('notion', 'notion.so', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
