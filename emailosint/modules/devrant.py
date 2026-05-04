from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def devrant(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': 'https://devrant.com',
        'Referer': 'https://devrant.com/forgot-password',
    }
    try:
        r = await client.post(
            'https://devrant.com/api/users/forgot-password',
            data={'email': email, 'app': '3'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('devrant', 'devrant.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('devrant', 'devrant.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    if data.get('success') is True or '"success":true' in body_lc:
        out.append(make_result('devrant', 'devrant.com', exists=True))
    elif data.get('success') is False or 'no user' in body_lc or 'not found' in body_lc or 'no account' in body_lc:
        out.append(make_result('devrant', 'devrant.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('devrant', 'devrant.com', exists=True))
    else:
        out.append(make_result('devrant', 'devrant.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
