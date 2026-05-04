from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def wordpress(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': 'https://wordpress.com',
        'Referer': 'https://wordpress.com/log-in',
    }
    try:
        r = await client.post(
            'https://public-api.wordpress.com/rest/v1.1/users/email/exists',
            data={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('wordpress', 'wordpress.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('wordpress', 'wordpress.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    available = data.get('available') if isinstance(data, dict) else None
    err_code = (data.get('error') or '').lower() if isinstance(data, dict) else ''
    if available is True:
        out.append(make_result('wordpress', 'wordpress.com', exists=False))
    elif available is False or err_code == 'taken' or 'already' in body_lc:
        out.append(make_result('wordpress', 'wordpress.com', exists=True))
    elif r.status_code == 200:
        out.append(make_result('wordpress', 'wordpress.com', exists=False))
    else:
        out.append(make_result('wordpress', 'wordpress.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
