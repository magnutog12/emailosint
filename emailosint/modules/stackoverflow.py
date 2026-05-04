from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def stackoverflow(email, client, out):
    try:
        pre = await client.get(
            'https://stackoverflow.com/users/account-recovery',
            headers={'User-Agent': random_user_agent()},
        )
    except Exception as exc:
        out.append(make_result('stackoverflow', 'stackoverflow.com', error=True, others={'errorMessage': str(exc)}))
        return
    fkey = ''
    body = pre.text or ''
    if 'name="fkey"' in body:
        try:
            fkey = body.split('name="fkey"', 1)[1].split('value="', 1)[1].split('"', 1)[0]
        except Exception:
            fkey = ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://stackoverflow.com',
        'Referer': 'https://stackoverflow.com/users/account-recovery',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://stackoverflow.com/users/account-recovery',
            data={'email': email, 'fkey': fkey},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('stackoverflow', 'stackoverflow.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('stackoverflow', 'stackoverflow.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'recovery email has been sent' in body_lc or 'we have sent a recovery email' in body_lc or 'an email is on its way' in body_lc:
        out.append(make_result('stackoverflow', 'stackoverflow.com', exists=True))
    elif 'no account is associated' in body_lc or 'no account associated' in body_lc or "doesn't match any" in body_lc or 'did not match any account' in body_lc:
        out.append(make_result('stackoverflow', 'stackoverflow.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('stackoverflow', 'stackoverflow.com', exists=True))
    else:
        out.append(make_result('stackoverflow', 'stackoverflow.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
