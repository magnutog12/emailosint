from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def freelancer(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.freelancer.com',
        'Referer': 'https://www.freelancer.com/login',
    }
    try:
        r = await client.get(
            'https://www.freelancer.com/api/users/0.1/users/email/check',
            params={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('freelancer', 'freelancer.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('freelancer', 'freelancer.com', rateLimit=True))
        return

    if r.status_code == 404:
        try:
            r2 = await client.post(
                'https://accounts.freelancer.com/login',
                data={'username': email, 'password': 'wrong-guess-do-not-match'},
                headers={**headers, 'Accept': 'text/html', 'Content-Type': 'application/x-www-form-urlencoded'},
            )
        except Exception as exc:
            out.append(make_result('freelancer', 'freelancer.com', error=True, others={'errorMessage': str(exc)}))
            return
        body_lc = (r2.text or '').lower()
        if 'incorrect password' in body_lc or 'wrong password' in body_lc:
            out.append(make_result('freelancer', 'freelancer.com', exists=True))
        elif 'no account' in body_lc or 'not registered' in body_lc or "doesn't exist" in body_lc:
            out.append(make_result('freelancer', 'freelancer.com', exists=False))
        else:
            out.append(make_result('freelancer', 'freelancer.com', error=True, others={'errorMessage': f'unexpected response ({r2.status_code})'}))
        return

    try:
        data = r.json()
    except Exception:
        data = {}
    result = data.get('result') if isinstance(data, dict) else None
    if isinstance(result, dict):
        if result.get('exists') is True or result.get('email_exists') is True:
            out.append(make_result('freelancer', 'freelancer.com', exists=True))
            return
        if result.get('exists') is False or result.get('email_exists') is False:
            out.append(make_result('freelancer', 'freelancer.com', exists=False))
            return
    out.append(make_result('freelancer', 'freelancer.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
