from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def patreon(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/vnd.api+json',
        'Origin': 'https://www.patreon.com',
        'Referer': 'https://www.patreon.com/login',
    }
    body = {
        'data': {
            'type': 'genericPatreonApi',
            'attributes': {'patreon_auth': {'email': email, 'password': 'wrong-guess-do-not-match'}},
        }
    }
    try:
        r = await client.post(
            'https://www.patreon.com/api/auth/log-in?include=user.null&fields[user]=email,full_name',
            json=body,
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('patreon', 'patreon.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('patreon', 'patreon.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    text_lc = (r.text or '').lower()
    errors = data.get('errors') or []
    code_titles = ' '.join(((e.get('code_name') or '') + ' ' + (e.get('title') or '')) for e in errors).lower()
    if 'invalid_email_password' in code_titles or 'incorrect' in code_titles or 'incorrect' in text_lc:
        out.append(make_result('patreon', 'patreon.com', exists=True))
    elif 'no_user_found' in code_titles or 'no account' in code_titles or 'no account' in text_lc or 'not been registered' in text_lc:
        out.append(make_result('patreon', 'patreon.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('patreon', 'patreon.com', exists=True))
    else:
        out.append(make_result('patreon', 'patreon.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
