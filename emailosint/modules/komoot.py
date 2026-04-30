from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def komoot(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Referer': 'https://www.komoot.com/signup'}
    try:
        r = await client.get(f'https://account.komoot.com/v1/signup/email/{email}/', headers=headers)
    except Exception as exc:
        out.append(make_result('komoot', 'komoot.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('komoot', 'komoot.com', rateLimit=True))
        return
    if r.status_code == 200:
        out.append(make_result('komoot', 'komoot.com', exists=True))
    elif r.status_code == 404:
        out.append(make_result('komoot', 'komoot.com', exists=False))
    else:
        out.append(make_result('komoot', 'komoot.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
