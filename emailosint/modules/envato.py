from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def envato(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://account.envato.com',
        'Referer': 'https://account.envato.com/forgot_password',
    }
    try:
        r = await client.post(
            'https://account.envato.com/forgot_password',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('envato', 'envato.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('envato', 'envato.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    msg = (data.get('error') or data.get('message') or '').lower()
    if 'no account' in msg or 'no user' in msg or "couldn't find" in body_lc or 'not registered' in body_lc:
        out.append(make_result('envato', 'envato.com', exists=False))
    elif r.status_code in (200, 201, 204) or 'sent' in body_lc or 'check your email' in body_lc:
        out.append(make_result('envato', 'envato.com', exists=True))
    else:
        out.append(make_result('envato', 'envato.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
