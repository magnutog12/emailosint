from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def codepen(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json, text/plain, */*', 'X-Requested-With': 'XMLHttpRequest', 'Origin': 'https://codepen.io', 'Referer': 'https://codepen.io/accounts/signup/user/free'}
    try:
        r = await client.post('https://codepen.io/accounts/duplicate_check', data={'attribute': 'email', 'value': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('codepen', 'codepen.io', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('codepen', 'codepen.io', rateLimit=True))
        return
    body = (r.text or '').lower()
    if 'already' in body or 'taken' in body or '"valid":false' in body:
        out.append(make_result('codepen', 'codepen.io', exists=True))
    elif r.status_code == 200:
        out.append(make_result('codepen', 'codepen.io', exists=False))
    else:
        out.append(make_result('codepen', 'codepen.io', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
