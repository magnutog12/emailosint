from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def _safe_get(client, url, headers):
    try:
        r = await client.get(url, headers=headers)
    except Exception:
        return None
    if r.status_code != 200:
        return None
    try:
        return r.json()
    except Exception:
        return None

async def _enrich(client, base_headers, login):
    profile = await _safe_get(client, f'https://api.github.com/users/{login}', base_headers)
    if profile is None:
        return None
    others = {}
    if profile.get('name'):
        others['FullName'] = profile['name']
    if profile.get('avatar_url'):
        others['AvatarUrl'] = profile['avatar_url']
    if profile.get('location'):
        others['Location'] = profile['location']
    if profile.get('company'):
        others['Company'] = profile['company']
    if profile.get('bio'):
        bio = profile['bio']
        others['Bio'] = bio[:140] + ('…' if len(bio) > 140 else '')
    if profile.get('blog'):
        others['Blog'] = profile['blog']
    if profile.get('twitter_username'):
        others['TwitterHandle'] = '@' + profile['twitter_username']
    if profile.get('hireable'):
        others['Hireable'] = True
    if (profile.get('public_repos') or 0) > 0:
        others['PublicRepos'] = profile['public_repos']
    if (profile.get('followers') or 0) > 0:
        others['Followers'] = profile['followers']
    if (profile.get('following') or 0) > 0:
        others['Following'] = profile['following']
    if profile.get('created_at'):
        others['AccountCreated'] = profile['created_at'][:10]
    socials = await _safe_get(client, f'https://api.github.com/users/{login}/social_accounts', base_headers)
    if isinstance(socials, list) and socials:
        formatted = ', '.join((f"{s.get('provider', '?')}:{s.get('url', '?')}" for s in socials[:8]))
        others['LinkedAccounts'] = formatted
    orgs = await _safe_get(client, f'https://api.github.com/users/{login}/orgs', base_headers)
    if isinstance(orgs, list) and orgs:
        names = [o.get('login') for o in orgs if o.get('login')]
        if names:
            others['Orgs'] = ', '.join(names[:6])
    return others

async def github(email, client, out):
    base_headers = {'User-Agent': random_user_agent(), 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}
    login = None
    try:
        r = await client.get('https://api.github.com/search/commits', params={'q': f'author-email:{email}', 'per_page': 1}, headers={**base_headers, 'Accept': 'application/vnd.github.cloak-preview+json'})
    except Exception as exc:
        out.append(make_result('github', 'github.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code in (403, 429):
        out.append(make_result('github', 'github.com', rateLimit=True))
        return
    if r.status_code == 200:
        try:
            data = r.json()
        except Exception:
            data = {}
        if (data.get('total_count') or 0) > 0:
            items = data.get('items') or []
            if items:
                author = items[0].get('author') or {}
                login = author.get('login')
    if not login:
        try:
            r2 = await client.get('https://api.github.com/search/users', params={'q': f'{email} in:email'}, headers=base_headers)
        except Exception as exc:
            out.append(make_result('github', 'github.com', error=True, others={'errorMessage': str(exc)}))
            return
        if r2.status_code in (403, 429):
            out.append(make_result('github', 'github.com', rateLimit=True))
            return
        if r2.status_code != 200:
            out.append(make_result('github', 'github.com', error=True, others={'errorMessage': f'unexpected status {r2.status_code}'}))
            return
        try:
            data = r2.json()
        except Exception:
            data = {}
        if (data.get('total_count') or 0) > 0:
            user = (data.get('items') or [{}])[0]
            login = user.get('login')
    if not login:
        out.append(make_result('github', 'github.com', exists=False))
        return
    others = {'Username': login, 'ProfileUrl': f'https://github.com/{login}'}
    enriched = await _enrich(client, base_headers, login)
    if enriched:
        others.update(enriched)
    out.append(make_result('github', 'github.com', exists=True, others=others))
