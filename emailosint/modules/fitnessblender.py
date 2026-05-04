from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def fitnessblender(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://www.fitnessblender.com',
        'Referer': 'https://www.fitnessblender.com/login',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://www.fitnessblender.com/api/account/forgot-password',
            data={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('fitnessblender', 'fitnessblender.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('fitnessblender', 'fitnessblender.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    msg = (data.get('error') or data.get('message') or '').lower()
    if 'not found' in msg or 'no account' in body_lc or "couldn't find" in body_lc or r.status_code == 404:
        out.append(make_result('fitnessblender', 'fitnessblender.com', exists=False))
    elif r.status_code in (200, 201, 204) or 'sent' in body_lc or 'check your email' in body_lc:
        out.append(make_result('fitnessblender', 'fitnessblender.com', exists=True))
    else:
        out.append(make_result('fitnessblender', 'fitnessblender.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
