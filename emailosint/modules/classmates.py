from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def classmates(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.classmates.com',
        'Referer': 'https://www.classmates.com/v/forgotPassword',
    }
    try:
        r = await client.post(
            'https://www.classmates.com/auth/v3/forgotPassword',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('classmates', 'classmates.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('classmates', 'classmates.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if r.status_code == 404 or 'not found' in body_lc or 'no account' in body_lc or 'is not registered' in body_lc:
        out.append(make_result('classmates', 'classmates.com', exists=False))
    elif r.status_code in (200, 201, 204) or 'sent' in body_lc or 'check your email' in body_lc:
        out.append(make_result('classmates', 'classmates.com', exists=True))
    else:
        out.append(make_result('classmates', 'classmates.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
