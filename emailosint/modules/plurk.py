from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def plurk(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.plurk.com',
        'Referer': 'https://www.plurk.com/Users/forgotPassword',
    }
    try:
        r = await client.post(
            'https://www.plurk.com/Users/sendForgetPasswordMail',
            data={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('plurk', 'plurk.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('plurk', 'plurk.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    success = data.get('success') if isinstance(data, dict) else None
    error = (data.get('error') or '').lower() if isinstance(data, dict) else ''
    if success is True or '"success":true' in body_lc:
        out.append(make_result('plurk', 'plurk.com', exists=True))
    elif 'not found' in error or 'no user' in error or 'no account' in body_lc or 'invalid_email' in body_lc:
        out.append(make_result('plurk', 'plurk.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('plurk', 'plurk.com', exists=True))
    else:
        out.append(make_result('plurk', 'plurk.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
