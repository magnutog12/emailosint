import json
from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def pinterest(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'X-Requested-With': 'XMLHttpRequest',
        'X-APP-VERSION': 'cb1f229',
        'X-Pinterest-AppState': 'active',
        'X-Pinterest-Source-Url': '/login/',
        'Origin': 'https://www.pinterest.com',
        'Referer': 'https://www.pinterest.com/login/',
    }
    payload = {'options': {'username_or_email': email, 'password': 'wrong-guess-do-not-match'}, 'context': {}}
    data = {'source_url': '/login/', 'data': json.dumps(payload)}
    try:
        r = await client.post('https://www.pinterest.com/resource/UserSessionResource/create/', data=data, headers=headers)
    except Exception as exc:
        out.append(make_result('pinterest', 'pinterest.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('pinterest', 'pinterest.com', rateLimit=True))
        return
    try:
        body = r.json()
    except Exception:
        body = {}
    resource_response = body.get('resource_response') or {}
    error = resource_response.get('error') or {}
    msg = (error.get('message') or '').lower()
    code = error.get('code')
    if 'incorrect password' in msg or code == 70:
        out.append(make_result('pinterest', 'pinterest.com', exists=True))
    elif 'not registered' in msg or "couldn't find" in msg or "couldn’t find" in msg or 'not been registered' in msg or code == 71:
        out.append(make_result('pinterest', 'pinterest.com', exists=False))
    elif resource_response.get('status') == 'success':
        out.append(make_result('pinterest', 'pinterest.com', exists=True))
    else:
        out.append(make_result('pinterest', 'pinterest.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
