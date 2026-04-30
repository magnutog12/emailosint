from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def vrbo(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json', 'Origin': 'https://www.vrbo.com', 'Referer': 'https://www.vrbo.com/auth/ui/signup'}
    try:
        r = await client.post('https://www.vrbo.com/auth/ui/lookup', json={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('vrbo', 'vrbo.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('vrbo', 'vrbo.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('emailExists') is True or data.get('exists') is True:
        out.append(make_result('vrbo', 'vrbo.com', exists=True))
    elif data.get('emailExists') is False or data.get('exists') is False:
        out.append(make_result('vrbo', 'vrbo.com', exists=False))
    else:
        out.append(make_result('vrbo', 'vrbo.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
