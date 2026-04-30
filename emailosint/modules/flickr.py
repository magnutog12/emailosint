from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def flickr(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Origin': 'https://www.flickr.com', 'Referer': 'https://www.flickr.com/signup'}
    try:
        r = await client.get('https://www.flickr.com/services/rest/', params={'method': 'flickr.people.findByEmail', 'find_email': email, 'format': 'json', 'nojsoncallback': '1', 'api_key': '9bc24eafdaedaaeb91e08aa913580fd0'}, headers=headers)
    except Exception as exc:
        out.append(make_result('flickr', 'flickr.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('flickr', 'flickr.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('stat') == 'ok' and data.get('user'):
        u = data['user']
        others = {}
        if u.get('nsid'):
            others['UserID'] = u['nsid']
        if u.get('username', {}).get('_content'):
            others['Username'] = u['username']['_content']
        out.append(make_result('flickr', 'flickr.com', exists=True, others=others or None))
    elif data.get('stat') == 'fail':
        out.append(make_result('flickr', 'flickr.com', exists=False))
    else:
        out.append(make_result('flickr', 'flickr.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
