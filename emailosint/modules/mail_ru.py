from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def mail_ru(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Origin': 'https://account.mail.ru', 'Referer': 'https://account.mail.ru/login'}
    try:
        r = await client.post('https://account.mail.ru/api/v1/user/exists', json={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('mail_ru', 'mail.ru', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('mail_ru', 'mail.ru', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body = data.get('body') or {}
    email_field = body.get('email') if isinstance(body, dict) else None
    if isinstance(email_field, dict) and email_field.get('error'):
        out.append(make_result('mail_ru', 'mail.ru', exists=False))
    elif data.get('status') == 200:
        out.append(make_result('mail_ru', 'mail.ru', exists=True))
    elif r.status_code == 200:
        out.append(make_result('mail_ru', 'mail.ru', exists=False))
    else:
        out.append(make_result('mail_ru', 'mail.ru', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
