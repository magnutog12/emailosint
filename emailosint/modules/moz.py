from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def moz(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://moz.com',
        'Referer': 'https://moz.com/login',
    }
    try:
        r = await client.post(
            'https://moz.com/api/login',
            json={'username': email, 'password': 'wrong-guess-do-not-match'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('moz', 'moz.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('moz', 'moz.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    err = (data.get('error') or data.get('message') or '').lower()
    if 'invalid password' in err or 'wrong password' in err or 'incorrect password' in err or 'invalid password' in body_lc:
        out.append(make_result('moz', 'moz.com', exists=True))
    elif 'user not found' in err or 'no account' in err or 'not registered' in err or 'no account' in body_lc:
        out.append(make_result('moz', 'moz.com', exists=False))
    else:
        out.append(make_result('moz', 'moz.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
