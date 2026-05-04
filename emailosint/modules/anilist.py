from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def anilist(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://anilist.co',
        'Referer': 'https://anilist.co/api2/oauth/login',
    }
    try:
        r = await client.post(
            'https://anilist.co/api2/oauth/login',
            json={'email': email, 'password': 'wrong-guess-do-not-match'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('anilist', 'anilist.co', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('anilist', 'anilist.co', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    msg = (data.get('error') or data.get('message') or '').lower()
    if 'incorrect' in msg or 'incorrect password' in body_lc or 'invalid password' in body_lc:
        out.append(make_result('anilist', 'anilist.co', exists=True))
    elif 'no user' in msg or 'no user' in body_lc or 'not found' in body_lc or "doesn't exist" in body_lc or 'no account' in body_lc:
        out.append(make_result('anilist', 'anilist.co', exists=False))
    elif r.status_code == 200:
        out.append(make_result('anilist', 'anilist.co', exists=True))
    else:
        out.append(make_result('anilist', 'anilist.co', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
