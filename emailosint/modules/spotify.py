from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def spotify(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Origin': 'https://www.spotify.com', 'Referer': 'https://www.spotify.com/signup/'}
    params = {'validate': '1', 'email': email}
    try:
        r = await client.get('https://spclient.wg.spotify.com/signup/public/v1/account', params=params, headers=headers)
    except Exception as exc:
        out.append(make_result('spotify', 'spotify.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('spotify', 'spotify.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    status = data.get('status')
    errors = data.get('errors') or {}
    if status == 20 or 'email' in errors:
        out.append(make_result('spotify', 'spotify.com', exists=True))
    elif status == 1:
        out.append(make_result('spotify', 'spotify.com', exists=False))
    else:
        out.append(make_result('spotify', 'spotify.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
