from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def myanimelist(email, client, out):
    try:
        pre = await client.get('https://myanimelist.net/password.php', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('myanimelist', 'myanimelist.net', error=True, others={'errorMessage': str(exc)}))
        return
    csrf = ''
    body = pre.text or ''
    if 'name="csrf_token"' in body:
        try:
            csrf = body.split('name="csrf_token"', 1)[1].split('value="', 1)[1].split('"', 1)[0]
        except Exception:
            csrf = ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://myanimelist.net',
        'Referer': 'https://myanimelist.net/password.php',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://myanimelist.net/password.php',
            data={'email': email, 'submit': 'Submit', 'csrf_token': csrf},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('myanimelist', 'myanimelist.net', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('myanimelist', 'myanimelist.net', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'no user account' in body_lc or 'no account' in body_lc or 'is not registered' in body_lc or 'cannot be found' in body_lc:
        out.append(make_result('myanimelist', 'myanimelist.net', exists=False))
    elif 'has been sent' in body_lc or 'check your email' in body_lc or 'will receive an email' in body_lc or 'reset link' in body_lc:
        out.append(make_result('myanimelist', 'myanimelist.net', exists=True))
    elif r.status_code == 200:
        out.append(make_result('myanimelist', 'myanimelist.net', error=True, others={'errorMessage': 'ambiguous mal response'}))
    else:
        out.append(make_result('myanimelist', 'myanimelist.net', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
