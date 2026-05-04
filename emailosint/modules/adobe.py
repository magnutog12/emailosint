from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def adobe(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
        'X-IMS-ClientID': 'adobedotcom2',
        'Origin': 'https://account.adobe.com',
        'Referer': 'https://account.adobe.com/',
    }
    try:
        r = await client.post(
            'https://auth.services.adobe.com/signin/v2/users/email_test',
            data={'username': email, 'client_id': 'adobedotcom2'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('adobe', 'adobe.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('adobe', 'adobe.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    status = data.get('status') if isinstance(data, dict) else None
    if status == 'EMAIL_TAKEN' or 'email_taken' in body_lc or 'taken' in body_lc:
        out.append(make_result('adobe', 'adobe.com', exists=True))
    elif status == 'EMAIL_AVAILABLE' or 'email_available' in body_lc or 'available' in body_lc:
        out.append(make_result('adobe', 'adobe.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('adobe', 'adobe.com', error=True, others={'errorMessage': 'ambiguous adobe response'}))
    else:
        out.append(make_result('adobe', 'adobe.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
