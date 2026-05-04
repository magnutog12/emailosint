from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def polarsteps(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.polarsteps.com',
        'Referer': 'https://www.polarsteps.com/login',
    }
    try:
        r = await client.post(
            'https://api.polarsteps.com/users/login',
            json={'email': email, 'password': 'wrong-guess-do-not-match'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('polarsteps', 'polarsteps.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('polarsteps', 'polarsteps.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    msg = (data.get('error') or data.get('message') or data.get('detail') or '').lower()
    if 'wrong password' in msg or 'incorrect password' in msg or 'invalid password' in msg or 'wrong password' in body_lc:
        out.append(make_result('polarsteps', 'polarsteps.com', exists=True))
    elif 'no user' in msg or 'not found' in msg or "doesn't exist" in msg or 'not found' in body_lc:
        out.append(make_result('polarsteps', 'polarsteps.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('polarsteps', 'polarsteps.com', exists=True))
    else:
        out.append(make_result('polarsteps', 'polarsteps.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
