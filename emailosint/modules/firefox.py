from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def firefox(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json', 'Origin': 'https://accounts.firefox.com', 'Referer': 'https://accounts.firefox.com/'}
    try:
        r = await client.post('https://api.accounts.firefox.com/v1/account/status', json={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('firefox', 'firefox.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('firefox', 'firefox.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('exists') is True:
        out.append(make_result('firefox', 'firefox.com', exists=True))
    elif data.get('exists') is False:
        out.append(make_result('firefox', 'firefox.com', exists=False))
    else:
        out.append(make_result('firefox', 'firefox.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
