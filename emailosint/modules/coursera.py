from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def coursera(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.coursera.org',
        'Referer': 'https://www.coursera.org/?authMode=login',
    }
    try:
        r = await client.post(
            'https://www.coursera.org/api/login/v3Ssr',
            json={'email': email, 'password': 'wrong-guess-do-not-match', 'webrequest': True},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('coursera', 'coursera.org', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('coursera', 'coursera.org', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if "couldn't find that email" in body_lc or 'no account' in body_lc or 'we don\'t recognize' in body_lc or "we don't recognize" in body_lc or 'invalid email' in body_lc:
        out.append(make_result('coursera', 'coursera.org', exists=False))
    elif 'incorrect password' in body_lc or 'wrong password' in body_lc or 'login.invalid_credentials' in body_lc:
        out.append(make_result('coursera', 'coursera.org', exists=True))
    elif r.status_code == 200:
        out.append(make_result('coursera', 'coursera.org', exists=True))
    else:
        out.append(make_result('coursera', 'coursera.org', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
