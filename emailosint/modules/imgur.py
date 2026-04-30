from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def imgur(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Origin': 'https://imgur.com', 'Referer': 'https://imgur.com/register'}
    try:
        r = await client.post('https://api.imgur.com/account/v1/emails/available', json={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('imgur', 'imgur.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('imgur', 'imgur.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    available = data.get('data', {}).get('available')
    if available is False:
        out.append(make_result('imgur', 'imgur.com', exists=True))
    elif available is True:
        out.append(make_result('imgur', 'imgur.com', exists=False))
    else:
        out.append(make_result('imgur', 'imgur.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
