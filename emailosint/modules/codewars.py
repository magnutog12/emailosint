from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def codewars(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.codewars.com',
        'Referer': 'https://www.codewars.com/users/sign_in',
    }
    try:
        r = await client.post(
            'https://www.codewars.com/api/v1/users/exists',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('codewars', 'codewars.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('codewars', 'codewars.com', rateLimit=True))
        return

    if r.status_code == 404:
        try:
            r2 = await client.post(
                'https://www.codewars.com/users/password',
                data={'user[email]': email},
                headers={**headers, 'Accept': 'text/html', 'Content-Type': 'application/x-www-form-urlencoded'},
            )
        except Exception as exc:
            out.append(make_result('codewars', 'codewars.com', error=True, others={'errorMessage': str(exc)}))
            return
        body_lc = (r2.text or '').lower()
        if 'not found' in body_lc or 'no account' in body_lc or "couldn't find" in body_lc or 'is not registered' in body_lc:
            out.append(make_result('codewars', 'codewars.com', exists=False))
        elif 'reset password instructions' in body_lc or 'an email has been sent' in body_lc or 'check your email' in body_lc:
            out.append(make_result('codewars', 'codewars.com', exists=True))
        else:
            out.append(make_result('codewars', 'codewars.com', error=True, others={'errorMessage': f'unexpected response ({r2.status_code})'}))
        return

    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('exists') is True:
        out.append(make_result('codewars', 'codewars.com', exists=True))
    elif data.get('exists') is False:
        out.append(make_result('codewars', 'codewars.com', exists=False))
    else:
        out.append(make_result('codewars', 'codewars.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
