from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def tellonym(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json', 'Referer': 'https://tellonym.me/login'}
    try:
        r = await client.post('https://api.tellonym.me/accounts/login', json={'email': email, 'password': ''}, headers=headers)
    except Exception as exc:
        out.append(make_result('tellonym', 'tellonym.me', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('tellonym', 'tellonym.me', rateLimit=True))
        return
    body = (r.text or '').lower()
    if 'wrong password' in body or 'incorrect' in body or 'passwordwrong' in body:
        out.append(make_result('tellonym', 'tellonym.me', exists=True))
    elif 'no account' in body or 'not found' in body or 'userdoesnotexist' in body:
        out.append(make_result('tellonym', 'tellonym.me', exists=False))
    else:
        out.append(make_result('tellonym', 'tellonym.me', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
