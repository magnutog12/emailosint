from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def walmart(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.walmart.com',
        'Referer': 'https://www.walmart.com/account/login',
    }
    try:
        r = await client.post(
            'https://www.walmart.com/account/electrode/api/signin',
            json={'username': email, 'password': 'wrong-guess-do-not-match'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('walmart', 'walmart.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('walmart', 'walmart.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    error_code = ''
    if isinstance(data, dict):
        errors = data.get('errors') or []
        if errors and isinstance(errors, list):
            error_code = (errors[0].get('errorCode') or errors[0].get('code') or '').upper()
    if 'invalid_username_or_password' in body_lc or error_code in ('INVALID_USERNAME_OR_PASSWORD', 'INVALID_PASSWORD'):
        out.append(make_result('walmart', 'walmart.com', exists=True))
    elif 'username_not_found' in body_lc or 'no account' in body_lc or error_code in ('USERNAME_NOT_FOUND', 'USER_NOT_FOUND'):
        out.append(make_result('walmart', 'walmart.com', exists=False))
    else:
        out.append(make_result('walmart', 'walmart.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
