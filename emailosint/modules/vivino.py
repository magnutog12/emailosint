from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def vivino(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.vivino.com',
        'Referer': 'https://www.vivino.com/users/sign_in',
    }
    try:
        r = await client.post(
            'https://www.vivino.com/api/users/forgot_password',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('vivino', 'vivino.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('vivino', 'vivino.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    msg = (data.get('error') or data.get('message') or '').lower()
    if r.status_code == 404 or 'not found' in msg or 'no user' in msg or 'no account' in body_lc:
        out.append(make_result('vivino', 'vivino.com', exists=False))
    elif r.status_code in (200, 201, 204) or 'sent' in body_lc or 'check your email' in body_lc:
        out.append(make_result('vivino', 'vivino.com', exists=True))
    else:
        out.append(make_result('vivino', 'vivino.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
