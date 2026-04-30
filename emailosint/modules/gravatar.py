import hashlib
from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def gravatar(email, client, out):
    digest = hashlib.md5(email.strip().lower().encode('utf-8')).hexdigest()
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json'}
    try:
        r = await client.get(f'https://en.gravatar.com/{digest}.json', headers=headers)
    except Exception as exc:
        out.append(make_result('gravatar', 'gravatar.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('gravatar', 'gravatar.com', rateLimit=True))
        return
    if r.status_code == 404:
        out.append(make_result('gravatar', 'gravatar.com', exists=False))
        return
    if r.status_code == 200:
        try:
            entries = r.json().get('entry') or []
            others = {}
            if entries:
                e0 = entries[0]
                if e0.get('displayName'):
                    others['FullName'] = e0['displayName']
                if e0.get('preferredUsername'):
                    others['Username'] = e0['preferredUsername']
                if e0.get('profileUrl'):
                    others['ProfileUrl'] = e0['profileUrl']
                if e0.get('currentLocation'):
                    others['Location'] = e0['currentLocation']
                if e0.get('aboutMe'):
                    bio = e0['aboutMe']
                    others['Bio'] = bio[:120] + ('…' if len(bio) > 120 else '')
                photos = e0.get('photos') or []
                if photos and photos[0].get('value'):
                    others['AvatarUrl'] = photos[0]['value']
                accounts = e0.get('accounts') or []
                if accounts:
                    others['LinkedAccounts'] = ', '.join((f"{a.get('shortname', '?')}:{a.get('username', '?')}" for a in accounts[:6]))
            out.append(make_result('gravatar', 'gravatar.com', exists=True, others=others or None))
        except Exception:
            out.append(make_result('gravatar', 'gravatar.com', exists=True))
        return
    out.append(make_result('gravatar', 'gravatar.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
