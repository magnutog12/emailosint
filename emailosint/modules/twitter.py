from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def twitter(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA', 'X-Twitter-Active-User': 'yes', 'Referer': 'https://twitter.com/i/flow/signup'}
    try:
        r = await client.get('https://api.twitter.com/i/users/email_available.json', params={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('twitter', 'twitter.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('twitter', 'twitter.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    taken = data.get('taken')
    if taken is True:
        out.append(make_result('twitter', 'twitter.com', exists=True))
    elif taken is False:
        out.append(make_result('twitter', 'twitter.com', exists=False))
    else:
        out.append(make_result('twitter', 'twitter.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
