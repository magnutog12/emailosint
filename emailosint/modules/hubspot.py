from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def hubspot(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://app.hubspot.com',
        'Referer': 'https://app.hubspot.com/signup-hubspot/crm',
    }
    try:
        r = await client.get(
            'https://api.hubspot.com/login-api/v1/login/status',
            params={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('hubspot', 'hubspot.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('hubspot', 'hubspot.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    if data.get('status') == 'EXISTING_USER' or '"existing_user"' in body_lc or '"hasaccount":true' in body_lc:
        out.append(make_result('hubspot', 'hubspot.com', exists=True))
    elif data.get('status') in ('NEW_USER', 'NO_USER') or '"no_user"' in body_lc or '"new_user"' in body_lc:
        out.append(make_result('hubspot', 'hubspot.com', exists=False))
    elif r.status_code == 404:
        out.append(make_result('hubspot', 'hubspot.com', exists=False))
    else:
        out.append(make_result('hubspot', 'hubspot.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
