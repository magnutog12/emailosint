from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def codecademy(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.codecademy.com',
        'Referer': 'https://www.codecademy.com/register',
    }
    try:
        r = await client.post(
            'https://www.codecademy.com/users/email-available',
            data={'user[email]': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('codecademy', 'codecademy.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('codecademy', 'codecademy.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    if data.get('available') is True or '"available":true' in body_lc:
        out.append(make_result('codecademy', 'codecademy.com', exists=False))
    elif data.get('available') is False or '"available":false' in body_lc or 'already' in body_lc or 'taken' in body_lc:
        out.append(make_result('codecademy', 'codecademy.com', exists=True))
    elif r.status_code == 200:
        out.append(make_result('codecademy', 'codecademy.com', exists=False))
    else:
        out.append(make_result('codecademy', 'codecademy.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
