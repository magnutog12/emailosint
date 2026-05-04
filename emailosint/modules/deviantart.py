from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def deviantart(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.deviantart.com',
        'Referer': 'https://www.deviantart.com/users/forgot',
    }
    try:
        r = await client.post(
            'https://www.deviantart.com/_napi/da-user-account/api/recover-password',
            data={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('deviantart', 'deviantart.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('deviantart', 'deviantart.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    if r.status_code == 200 and (data.get('success') is True or 'sent' in body_lc or 'check your email' in body_lc):
        out.append(make_result('deviantart', 'deviantart.com', exists=True))
    elif r.status_code == 404 or 'no account' in body_lc or 'not found' in body_lc or 'is not associated' in body_lc:
        out.append(make_result('deviantart', 'deviantart.com', exists=False))
    elif r.status_code == 400 and ('invalid' in body_lc or 'errors' in body_lc):
        out.append(make_result('deviantart', 'deviantart.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('deviantart', 'deviantart.com', exists=True))
    else:
        out.append(make_result('deviantart', 'deviantart.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
