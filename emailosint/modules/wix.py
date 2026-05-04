from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def wix(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://users.wix.com',
        'Referer': 'https://users.wix.com/signin',
    }
    try:
        r = await client.post(
            'https://users.wix.com/_api/iam/authentication/v2/auth/email-validate',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('wix', 'wix.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('wix', 'wix.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    state = (data.get('state') or data.get('userState') or '').upper() if isinstance(data, dict) else ''
    if state in ('EXISTING', 'EXISTING_USER', 'REGISTERED') or data.get('exists') is True or '"existing"' in body_lc:
        out.append(make_result('wix', 'wix.com', exists=True))
    elif state in ('NEW', 'NEW_USER', 'UNREGISTERED') or data.get('exists') is False or '"new_user"' in body_lc:
        out.append(make_result('wix', 'wix.com', exists=False))
    else:
        out.append(make_result('wix', 'wix.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
