from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def deezer(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.deezer.com',
        'Referer': 'https://www.deezer.com/login',
    }
    try:
        r = await client.get(
            'https://www.deezer.com/ajax/gw-light.php',
            params={'method': 'deezer.checkEmail', 'input': '3', 'api_version': '1.0', 'api_token': '', 'EMAIL': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('deezer', 'deezer.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('deezer', 'deezer.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    results = data.get('results') if isinstance(data, dict) else None
    if isinstance(results, dict):
        if results.get('EMAIL_EXISTS') in (True, 1, '1'):
            out.append(make_result('deezer', 'deezer.com', exists=True))
            return
        if results.get('EMAIL_EXISTS') in (False, 0, '0'):
            out.append(make_result('deezer', 'deezer.com', exists=False))
            return
    body_lc = (r.text or '').lower()
    if '"email_exists":true' in body_lc:
        out.append(make_result('deezer', 'deezer.com', exists=True))
    elif '"email_exists":false' in body_lc:
        out.append(make_result('deezer', 'deezer.com', exists=False))
    else:
        out.append(make_result('deezer', 'deezer.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
