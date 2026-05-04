from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def nextdoor(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://nextdoor.com',
        'Referer': 'https://nextdoor.com/login/',
    }
    try:
        r = await client.post(
            'https://nextdoor.com/api/gqlgw/account/exists/',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('nextdoor', 'nextdoor.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('nextdoor', 'nextdoor.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    if r.status_code == 404:
        try:
            r2 = await client.post(
                'https://nextdoor.com/api/forgot_password/',
                json={'email': email},
                headers=headers,
            )
        except Exception as exc:
            out.append(make_result('nextdoor', 'nextdoor.com', error=True, others={'errorMessage': str(exc)}))
            return
        body2 = (r2.text or '').lower()
        if 'no account' in body2 or 'not found' in body2 or "doesn't have" in body2:
            out.append(make_result('nextdoor', 'nextdoor.com', exists=False))
        elif 'sent' in body2 or 'check your email' in body2 or r2.status_code in (200, 201, 204):
            out.append(make_result('nextdoor', 'nextdoor.com', exists=True))
        else:
            out.append(make_result('nextdoor', 'nextdoor.com', error=True, others={'errorMessage': f'unexpected response ({r2.status_code})'}))
        return
    if data.get('exists') is True or data.get('hasAccount') is True or '"exists":true' in body_lc:
        out.append(make_result('nextdoor', 'nextdoor.com', exists=True))
    elif data.get('exists') is False or '"exists":false' in body_lc:
        out.append(make_result('nextdoor', 'nextdoor.com', exists=False))
    else:
        out.append(make_result('nextdoor', 'nextdoor.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
