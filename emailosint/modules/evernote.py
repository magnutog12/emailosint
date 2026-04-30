from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def evernote(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Referer': 'https://www.evernote.com/Register.action'}
    try:
        r = await client.get('https://www.evernote.com/Registration.action', params={'username': email, 'checkEmail': 'true'}, headers=headers)
    except Exception as exc:
        out.append(make_result('evernote', 'evernote.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('evernote', 'evernote.com', rateLimit=True))
        return
    body = (r.text or '').lower()
    if 'already' in body or 'taken' in body or 'exists' in body:
        out.append(make_result('evernote', 'evernote.com', exists=True))
    elif r.status_code == 200:
        out.append(make_result('evernote', 'evernote.com', exists=False))
    else:
        out.append(make_result('evernote', 'evernote.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
