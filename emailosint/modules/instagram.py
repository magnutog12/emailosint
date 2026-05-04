from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def instagram(email, client, out):
    try:
        pre = await client.get('https://www.instagram.com/accounts/emailsignup/', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('instagram', 'instagram.com', error=True, others={'errorMessage': str(exc)}))
        return
    csrftoken = pre.cookies.get('csrftoken') or ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': '*/*',
        'X-CSRFToken': csrftoken,
        'X-IG-App-ID': '936619743392459',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.instagram.com',
        'Referer': 'https://www.instagram.com/accounts/emailsignup/',
    }
    try:
        r = await client.post(
            'https://www.instagram.com/api/v1/web/accounts/check_email/',
            data={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('instagram', 'instagram.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('instagram', 'instagram.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    errors = data.get('errors') or {}
    if 'email' in errors:
        msgs = ' '.join(str(m).lower() for m in errors['email'])
        if 'taken' in msgs or 'already' in msgs:
            out.append(make_result('instagram', 'instagram.com', exists=True))
            return
        if 'invalid' in msgs or 'enter a valid' in msgs:
            out.append(make_result('instagram', 'instagram.com', error=True, others={'errorMessage': 'instagram rejected email format'}))
            return
    if data.get('valid') is True or data.get('email_is_valid') is True:
        out.append(make_result('instagram', 'instagram.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('instagram', 'instagram.com', exists=False))
    else:
        out.append(make_result('instagram', 'instagram.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
