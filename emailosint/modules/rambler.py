from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def rambler(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Referer': 'https://id.rambler.ru/login-20'}
    try:
        r = await client.get('https://id.rambler.ru/api/login/email/exists', params={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('rambler', 'rambler.ru', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('rambler', 'rambler.ru', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body = (r.text or '').strip()
    if data.get('exists') is True:
        out.append(make_result('rambler', 'rambler.ru', exists=True))
    elif data.get('exists') is False:
        out.append(make_result('rambler', 'rambler.ru', exists=False))
    elif r.status_code == 200 and (not body):
        out.append(make_result('rambler', 'rambler.ru', exists=False))
    else:
        out.append(make_result('rambler', 'rambler.ru', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
