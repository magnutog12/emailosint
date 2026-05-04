from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def justwatch(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.justwatch.com',
        'Referer': 'https://www.justwatch.com/',
    }
    try:
        r = await client.post(
            'https://apis.justwatch.com/userapi/account/password_reset',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('justwatch', 'justwatch.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('justwatch', 'justwatch.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if r.status_code in (200, 201, 204) or 'sent' in body_lc:
        out.append(make_result('justwatch', 'justwatch.com', exists=True))
    elif r.status_code in (404, 422) or 'not found' in body_lc or 'no account' in body_lc:
        out.append(make_result('justwatch', 'justwatch.com', exists=False))
    else:
        out.append(make_result('justwatch', 'justwatch.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
