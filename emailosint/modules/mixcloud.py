from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def mixcloud(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.mixcloud.com',
        'Referer': 'https://www.mixcloud.com/signup/',
    }
    try:
        r = await client.post(
            'https://www.mixcloud.com/authentication/check-email/',
            data={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('mixcloud', 'mixcloud.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('mixcloud', 'mixcloud.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    if data.get('email_taken') is True or 'already' in body_lc or 'taken' in body_lc:
        out.append(make_result('mixcloud', 'mixcloud.com', exists=True))
    elif data.get('email_taken') is False or r.status_code == 200:
        out.append(make_result('mixcloud', 'mixcloud.com', exists=False))
    else:
        out.append(make_result('mixcloud', 'mixcloud.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
