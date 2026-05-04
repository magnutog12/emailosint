from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def mewe(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://mewe.com',
        'Referer': 'https://mewe.com/login',
    }
    try:
        r = await client.post(
            'https://mewe.com/api/v2/auth/identify',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('mewe', 'mewe.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('mewe', 'mewe.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    if r.status_code == 200 and (data.get('exists') is True or data.get('userExists') is True or 'authmethod' in body_lc):
        out.append(make_result('mewe', 'mewe.com', exists=True))
    elif r.status_code in (404, 400) or data.get('exists') is False or 'not found' in body_lc or 'no account' in body_lc:
        out.append(make_result('mewe', 'mewe.com', exists=False))
    else:
        out.append(make_result('mewe', 'mewe.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
