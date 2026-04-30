from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def tumblr(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'X-Requested-With': 'XMLHttpRequest', 'Origin': 'https://www.tumblr.com', 'Referer': 'https://www.tumblr.com/register'}
    try:
        r = await client.post('https://www.tumblr.com/svc/account/register', data={'determine_email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('tumblr', 'tumblr.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('tumblr', 'tumblr.com', rateLimit=True))
        return
    body = (r.text or '').lower()
    if 'this email address is already in use' in body or ('"email":' in body and 'already' in body):
        out.append(make_result('tumblr', 'tumblr.com', exists=True))
    elif r.status_code in (200, 400, 422):
        out.append(make_result('tumblr', 'tumblr.com', exists=False))
    else:
        out.append(make_result('tumblr', 'tumblr.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
