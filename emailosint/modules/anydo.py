from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def anydo(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://desktop.any.do',
        'Referer': 'https://desktop.any.do/',
    }
    try:
        r = await client.get(
            'https://sm-prod2.any.do/api/v13/me',
            params={'j_username': email, 'j_password': 'wrong-guess-do-not-match'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('anydo', 'any.do', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('anydo', 'any.do', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'invalid_password' in body_lc or 'wrong password' in body_lc or 'incorrect password' in body_lc:
        out.append(make_result('anydo', 'any.do', exists=True))
    elif 'user_not_found' in body_lc or 'no user' in body_lc or 'not registered' in body_lc:
        out.append(make_result('anydo', 'any.do', exists=False))
    elif r.status_code == 401:
        out.append(make_result('anydo', 'any.do', exists=True))
    elif r.status_code == 404:
        out.append(make_result('anydo', 'any.do', exists=False))
    else:
        out.append(make_result('anydo', 'any.do', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
