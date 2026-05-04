from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def stremio(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.stremio.com',
        'Referer': 'https://www.stremio.com/login',
    }
    try:
        r = await client.post(
            'https://api.strem.io/api/login',
            json={'email': email, 'password': 'wrong-guess-do-not-match', 'type': 'Login'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('stremio', 'stremio.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('stremio', 'stremio.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    err = data.get('error') if isinstance(data, dict) else None
    msg = ''
    code = None
    if isinstance(err, dict):
        msg = (err.get('message') or '').lower()
        code = err.get('code')
    body_lc = (r.text or '').lower()
    if 'wrong password' in msg or 'incorrect' in msg or code == 2:
        out.append(make_result('stremio', 'stremio.com', exists=True))
    elif 'user not found' in msg or 'no user' in msg or code == 1 or 'unknown user' in body_lc:
        out.append(make_result('stremio', 'stremio.com', exists=False))
    elif data.get('result'):
        out.append(make_result('stremio', 'stremio.com', exists=True))
    else:
        out.append(make_result('stremio', 'stremio.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
