from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def duolingo(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json'}
    try:
        r = await client.get('https://www.duolingo.com/2017-06-30/users', params={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('duolingo', 'duolingo.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('duolingo', 'duolingo.com', rateLimit=True))
        return
    if r.status_code != 200:
        out.append(make_result('duolingo', 'duolingo.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    users = data.get('users') or []
    if not isinstance(users, list):
        out.append(make_result('duolingo', 'duolingo.com', error=True, others={'errorMessage': 'unexpected response shape'}))
        return
    if not users:
        out.append(make_result('duolingo', 'duolingo.com', exists=False))
        return
    user = users[0]
    others = {}
    if user.get('username'):
        others['Username'] = user['username']
    if user.get('name'):
        others['FullName'] = user['name']
    if user.get('picture'):
        pic = user['picture']
        if pic.startswith('//'):
            pic = 'https:' + pic
        others['AvatarUrl'] = pic
    if user.get('streak'):
        others['Streak'] = user['streak']
    out.append(make_result('duolingo', 'duolingo.com', exists=True, others=others or None))
