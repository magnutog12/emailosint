from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def crazygames(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.crazygames.com',
        'Referer': 'https://www.crazygames.com/',
    }
    try:
        r = await client.post(
            'https://api.crazygames.com/v3/user/forgotPassword',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('crazygames', 'crazygames.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('crazygames', 'crazygames.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if r.status_code == 404 or 'not found' in body_lc or 'no user' in body_lc or 'no account' in body_lc:
        out.append(make_result('crazygames', 'crazygames.com', exists=False))
    elif r.status_code in (200, 201, 204) or 'sent' in body_lc or 'check your email' in body_lc:
        out.append(make_result('crazygames', 'crazygames.com', exists=True))
    else:
        out.append(make_result('crazygames', 'crazygames.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
