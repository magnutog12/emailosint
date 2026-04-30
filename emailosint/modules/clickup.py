from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def clickup(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json'}
    try:
        r = await client.post('https://api.clickup.com/v1/login', json={'email': email, 'password': 'wrong-guess-do-not-match'}, headers=headers)
    except Exception as exc:
        out.append(make_result('clickup', 'clickup.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('clickup', 'clickup.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    ecode = data.get('ECODE') or ''
    err_msg = (data.get('err') or '').lower()
    if ecode == 'BA_005' or 'no account' in err_msg:
        out.append(make_result('clickup', 'clickup.com', exists=False))
        return
    if ecode and r.status_code in (400, 401, 403):
        out.append(make_result('clickup', 'clickup.com', exists=True))
        return
    if r.status_code in (200, 201, 202):
        out.append(make_result('clickup', 'clickup.com', exists=True))
        return
    out.append(make_result('clickup', 'clickup.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
