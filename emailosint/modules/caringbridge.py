from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def caringbridge(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Referer': 'https://www.caringbridge.org/signup'}
    try:
        r = await client.get('https://www.caringbridge.org/api/users/email-status', params={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('caringbridge', 'caringbridge.org', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('caringbridge', 'caringbridge.org', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('exists') is True or data.get('registered') is True:
        out.append(make_result('caringbridge', 'caringbridge.org', exists=True))
    elif r.status_code == 200:
        out.append(make_result('caringbridge', 'caringbridge.org', exists=False))
    else:
        out.append(make_result('caringbridge', 'caringbridge.org', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
