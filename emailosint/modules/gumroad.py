from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def gumroad(email, client, out):
    try:
        pre = await client.get('https://app.gumroad.com/forgot_password', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('gumroad', 'gumroad.com', error=True, others={'errorMessage': str(exc)}))
        return
    csrf = ''
    body = pre.text or ''
    marker = 'name="csrf-token" content="'
    if marker in body:
        try:
            csrf = body.split(marker, 1)[1].split('"', 1)[0]
        except Exception:
            csrf = ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'X-CSRF-Token': csrf,
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://app.gumroad.com',
        'Referer': 'https://app.gumroad.com/forgot_password',
    }
    try:
        r = await client.post(
            'https://app.gumroad.com/users/password',
            data={'user[login]': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('gumroad', 'gumroad.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('gumroad', 'gumroad.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    msg = (data.get('message') or '').lower()
    success = data.get('success')
    if success is True or 'sent' in msg or 'check your email' in body_lc or 'will receive' in body_lc:
        out.append(make_result('gumroad', 'gumroad.com', exists=True))
    elif success is False or 'not found' in msg or 'no account' in body_lc or "couldn't find" in body_lc or 'is not registered' in body_lc:
        out.append(make_result('gumroad', 'gumroad.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('gumroad', 'gumroad.com', exists=True))
    else:
        out.append(make_result('gumroad', 'gumroad.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
