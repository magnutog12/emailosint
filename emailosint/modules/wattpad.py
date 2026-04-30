from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def wattpad(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json'}
    try:
        r = await client.get('https://www.wattpad.com/api/v3/users', params={'email': email, 'fields': 'email'}, headers=headers)
    except Exception as exc:
        out.append(make_result('wattpad', 'wattpad.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('wattpad', 'wattpad.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = None
    if isinstance(data, list) and len(data) > 0:
        out.append(make_result('wattpad', 'wattpad.com', exists=True))
    elif isinstance(data, list):
        out.append(make_result('wattpad', 'wattpad.com', exists=False))
    elif r.status_code == 404:
        out.append(make_result('wattpad', 'wattpad.com', exists=False))
    else:
        out.append(make_result('wattpad', 'wattpad.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
