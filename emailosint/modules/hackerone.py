from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def hackerone(email, client, out):
    try:
        pre = await client.get('https://hackerone.com/users/sign_in', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('hackerone', 'hackerone.com', error=True, others={'errorMessage': str(exc)}))
        return
    csrftoken = pre.cookies.get('_hackerone_session') or ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://hackerone.com',
        'Referer': 'https://hackerone.com/users/password/new',
    }
    try:
        r = await client.post(
            'https://hackerone.com/users/password',
            data={'user[email]': email},
            headers={**headers, 'Accept': 'text/html', 'Content-Type': 'application/x-www-form-urlencoded'},
        )
    except Exception as exc:
        out.append(make_result('hackerone', 'hackerone.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('hackerone', 'hackerone.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'not found' in body_lc or "couldn't find" in body_lc or 'no account' in body_lc or 'is not registered' in body_lc:
        out.append(make_result('hackerone', 'hackerone.com', exists=False))
    elif 'reset password instructions' in body_lc or 'check your email' in body_lc or 'an email has been sent' in body_lc or 'will receive an email' in body_lc:
        out.append(make_result('hackerone', 'hackerone.com', exists=True))
    elif r.status_code in (200, 302):
        out.append(make_result('hackerone', 'hackerone.com', error=True, others={'errorMessage': 'ambiguous hackerone response'}))
    else:
        out.append(make_result('hackerone', 'hackerone.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
