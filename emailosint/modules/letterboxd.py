from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def letterboxd(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json, text/plain, */*',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://letterboxd.com',
        'Referer': 'https://letterboxd.com/sign-in/',
    }
    try:
        r = await client.post(
            'https://letterboxd.com/user/forgotten-password-request/',
            data={'emailAddress': email, '__csrf': 'guest'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('letterboxd', 'letterboxd.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('letterboxd', 'letterboxd.com', rateLimit=True))
        return
    body = (r.text or '').lower()
    if 'no member with that' in body or 'no account' in body or 'not registered' in body or 'we have no record' in body:
        out.append(make_result('letterboxd', 'letterboxd.com', exists=False))
    elif 'an email has been sent' in body or 'check your email' in body or 'reset link' in body or 'instructions to reset' in body:
        out.append(make_result('letterboxd', 'letterboxd.com', exists=True))
    elif r.status_code == 200:
        out.append(make_result('letterboxd', 'letterboxd.com', error=True, others={'errorMessage': 'ambiguous letterboxd response'}))
    else:
        out.append(make_result('letterboxd', 'letterboxd.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
