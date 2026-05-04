from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def amazon(email, client, out):
    try:
        pre = await client.get(
            'https://www.amazon.com/ap/signin',
            params={
                'openid.pape.max_auth_age': '0',
                'openid.return_to': 'https://www.amazon.com/?ref_=nav_signin',
                'openid.identity': 'http://specs.openid.net/auth/2.0/identifier_select',
                'openid.assoc_handle': 'usflex',
                'openid.mode': 'checkid_setup',
                'openid.claimed_id': 'http://specs.openid.net/auth/2.0/identifier_select',
                'openid.ns': 'http://specs.openid.net/auth/2.0',
            },
            headers={'User-Agent': random_user_agent()},
        )
    except Exception as exc:
        out.append(make_result('amazon', 'amazon.com', error=True, others={'errorMessage': str(exc)}))
        return
    body = pre.text or ''
    hidden = {}
    for key in ('appActionToken', 'appAction', 'openid.return_to', 'prevRID', 'workflowState', 'create', 'metadata1'):
        marker = f'name="{key}"'
        if marker in body:
            try:
                chunk = body.split(marker, 1)[1].split('value="', 1)[1].split('"', 1)[0]
                hidden[key] = chunk
            except Exception:
                pass
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://www.amazon.com',
        'Referer': str(pre.url),
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    form = {**hidden, 'email': email, 'password': 'wrong-guess-do-not-match'}
    try:
        r = await client.post('https://www.amazon.com/ap/signin', data=form, headers=headers)
    except Exception as exc:
        out.append(make_result('amazon', 'amazon.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('amazon', 'amazon.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'we cannot find an account with that email' in body_lc or 'cannot find an account' in body_lc or "we couldn't find an account" in body_lc or 'no account found' in body_lc:
        out.append(make_result('amazon', 'amazon.com', exists=False))
    elif 'your password is incorrect' in body_lc or 'password is incorrect' in body_lc or 'auth-error-message-box' in body_lc:
        out.append(make_result('amazon', 'amazon.com', exists=True))
    elif 'enter the characters you see' in body_lc or 'captcha' in body_lc:
        out.append(make_result('amazon', 'amazon.com', error=True, others={'errorMessage': 'amazon captcha challenge'}))
    else:
        out.append(make_result('amazon', 'amazon.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
