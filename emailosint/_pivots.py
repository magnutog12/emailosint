from __future__ import annotations
import re
from typing import Optional
import httpx
from emailosint.core import make_result
from emailosint.useragents import random_user_agent
_KEYBASE_USERNAME_RE = re.compile('^[A-Za-z0-9_]{2,16}$')
_REDDIT_USERNAME_RE = re.compile('^[A-Za-z0-9_\\-]{3,20}$')
_HN_USERNAME_RE = re.compile('^[A-Za-z0-9_\\-]{2,15}$')
_TWITCH_USERNAME_RE = re.compile('^[A-Za-z0-9_]{4,25}$')
_MASTODON_USERNAME_RE = re.compile('^[A-Za-z0-9_]{1,30}$')

async def keybase_pivot(username: str, client: httpx.AsyncClient) -> Optional[dict]:
    if not _KEYBASE_USERNAME_RE.fullmatch(username):
        return None
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json'}
    try:
        r = await client.get('https://keybase.io/_/api/1.0/user/lookup.json', params={'usernames': username, 'fields': 'basics,profile,proofs_summary,pictures'}, headers=headers)
    except Exception as exc:
        return make_result('keybase', 'keybase.io', error=True, others={'errorMessage': str(exc), 'pivotedFromUsername': username})
    if r.status_code == 429:
        return make_result('keybase', 'keybase.io', rateLimit=True, others={'pivotedFromUsername': username})
    try:
        data = r.json()
    except Exception:
        data = {}
    them = data.get('them') or []
    user = them[0] if them and them[0] else None
    if not user:
        return make_result('keybase', 'keybase.io', exists=False, others={'pivotedFromUsername': username})
    others: dict = {'pivotedFromUsername': username, 'Username': username, 'ProfileUrl': f'https://keybase.io/{username}'}
    profile = user.get('profile') or {}
    if profile.get('full_name'):
        others['FullName'] = profile['full_name']
    if profile.get('location'):
        others['Location'] = profile['location']
    if profile.get('bio'):
        bio = profile['bio']
        others['Bio'] = bio[:140] + ('…' if len(bio) > 140 else '')
    pictures = user.get('pictures') or {}
    primary = pictures.get('primary') or {}
    if primary.get('url'):
        others['AvatarUrl'] = primary['url']
    proofs = user.get('proofs_summary') or {}
    by_proof_type = proofs.get('all') or []
    if by_proof_type:
        linked = []
        for proof in by_proof_type[:8]:
            ptype = proof.get('proof_type') or '?'
            handle = proof.get('nametag') or proof.get('service_url') or '?'
            linked.append(f'{ptype}:{handle}')
        if linked:
            others['LinkedAccounts'] = ', '.join(linked)
    return make_result('keybase', 'keybase.io', exists=True, others=others)

async def reddit_pivot(username: str, client: httpx.AsyncClient) -> Optional[dict]:
    if not _REDDIT_USERNAME_RE.fullmatch(username):
        return None
    headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36', 'Accept': 'application/json,text/plain,*/*', 'Accept-Language': 'en-US,en;q=0.9', 'sec-ch-ua': '"Chromium";v="124", "Google Chrome";v="124"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Linux"', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin'}
    try:
        r = await client.get(f'https://www.reddit.com/user/{username}/about.json', headers=headers)
    except Exception as exc:
        return make_result('reddit', 'reddit.com', error=True, others={'errorMessage': str(exc), 'pivotedFromUsername': username})
    if r.status_code == 429:
        return make_result('reddit', 'reddit.com', rateLimit=True, others={'pivotedFromUsername': username})
    if r.status_code == 404:
        return make_result('reddit', 'reddit.com', exists=False, others={'pivotedFromUsername': username})
    if r.status_code != 200:
        return make_result('reddit', 'reddit.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}', 'pivotedFromUsername': username})
    try:
        data = r.json().get('data') or {}
    except Exception:
        data = {}
    if data.get('is_suspended') is True:
        return make_result('reddit', 'reddit.com', exists=True, others={'pivotedFromUsername': username, 'Username': username, 'ProfileUrl': f'https://reddit.com/user/{username}', 'Status': 'suspended'})
    others = {'pivotedFromUsername': username, 'Username': username, 'ProfileUrl': f'https://reddit.com/user/{username}'}
    if data.get('name') and data['name'] != username:
        others['RedditName'] = data['name']
    sub = data.get('subreddit') or {}
    if sub.get('title'):
        others['FullName'] = sub['title']
    if sub.get('public_description'):
        bio = sub['public_description']
        others['Bio'] = bio[:140] + ('…' if len(bio) > 140 else '')
    if data.get('icon_img'):
        others['AvatarUrl'] = data['icon_img'].split('?', 1)[0]
    if data.get('total_karma') is not None:
        others['Karma'] = data['total_karma']
    if data.get('created_utc'):
        from datetime import datetime, timezone
        dt = datetime.fromtimestamp(data['created_utc'], tz=timezone.utc)
        others['AccountCreated'] = dt.strftime('%Y-%m-%d')
    return make_result('reddit', 'reddit.com', exists=True, others=others)

async def hackernews_pivot(username: str, client: httpx.AsyncClient) -> Optional[dict]:
    if not _HN_USERNAME_RE.fullmatch(username):
        return None
    try:
        r = await client.get(f'https://hacker-news.firebaseio.com/v0/user/{username}.json', headers={'User-Agent': random_user_agent(), 'Accept': 'application/json'})
    except Exception as exc:
        return make_result('hackernews', 'news.ycombinator.com', error=True, others={'errorMessage': str(exc), 'pivotedFromUsername': username})
    if r.status_code != 200:
        return make_result('hackernews', 'news.ycombinator.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}', 'pivotedFromUsername': username})
    try:
        data = r.json()
    except Exception:
        data = None
    if data is None:
        return make_result('hackernews', 'news.ycombinator.com', exists=False, others={'pivotedFromUsername': username})
    others = {'pivotedFromUsername': username, 'Username': username, 'ProfileUrl': f'https://news.ycombinator.com/user?id={username}'}
    if data.get('karma') is not None:
        others['Karma'] = data['karma']
    if data.get('about'):
        bio = data['about']
        bio = re.sub('<[^>]+>', '', bio)
        others['Bio'] = bio[:140] + ('…' if len(bio) > 140 else '')
    if data.get('created'):
        from datetime import datetime, timezone
        dt = datetime.fromtimestamp(data['created'], tz=timezone.utc)
        others['AccountCreated'] = dt.strftime('%Y-%m-%d')
    return make_result('hackernews', 'news.ycombinator.com', exists=True, others=others)

async def twitch_pivot(username: str, client: httpx.AsyncClient) -> Optional[dict]:
    if not _TWITCH_USERNAME_RE.fullmatch(username):
        return None
    headers = {'User-Agent': random_user_agent(), 'Client-Id': 'kimne78kx3ncx6brgo4mv6wki5h1ko', 'Content-Type': 'application/json'}
    payload = [{'operationName': 'UseLive', 'variables': {'channelLogin': username}, 'extensions': {'persistedQuery': {'version': 1, 'sha256Hash': '639d5f11bfb8bf3053b424d9ef650d04c4ebb7d94711d644afb08fe9a0fad5d9'}}}]
    try:
        r = await client.post('https://gql.twitch.tv/gql', json=payload, headers=headers)
    except Exception as exc:
        return make_result('twitch', 'twitch.tv', error=True, others={'errorMessage': str(exc), 'pivotedFromUsername': username})
    if r.status_code != 200:
        return make_result('twitch', 'twitch.tv', error=True, others={'errorMessage': f'unexpected status {r.status_code}', 'pivotedFromUsername': username})
    try:
        body = r.json()
    except Exception:
        body = []
    user = None
    if isinstance(body, list) and body:
        user = (body[0].get('data') or {}).get('user')
    if not user:
        return make_result('twitch', 'twitch.tv', exists=False, others={'pivotedFromUsername': username})
    others = {'pivotedFromUsername': username, 'Username': user.get('login') or username, 'ProfileUrl': f"https://twitch.tv/{user.get('login') or username}"}
    if user.get('id'):
        others['UserId'] = user['id']
    return make_result('twitch', 'twitch.tv', exists=True, others=others)

async def stackoverflow_pivot(username: str, client: httpx.AsyncClient) -> Optional[dict]:
    if len(username) < 2:
        return None
    try:
        r = await client.get('https://api.stackexchange.com/2.3/users', params={'inname': username, 'site': 'stackoverflow', 'pagesize': 5, 'order': 'desc', 'sort': 'reputation'}, headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        return make_result('stackoverflow', 'stackoverflow.com', error=True, others={'errorMessage': str(exc), 'pivotedFromUsername': username})
    if r.status_code != 200:
        return make_result('stackoverflow', 'stackoverflow.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}', 'pivotedFromUsername': username})
    try:
        data = r.json()
    except Exception:
        data = {}
    items = data.get('items') or []
    exact = next((u for u in items if (u.get('display_name') or '').lower() == username.lower()), None)
    if not exact:
        return make_result('stackoverflow', 'stackoverflow.com', exists=False, others={'pivotedFromUsername': username})
    others = {'pivotedFromUsername': username, 'Username': exact.get('display_name'), 'ProfileUrl': exact.get('link')}
    if exact.get('reputation') is not None:
        others['Reputation'] = exact['reputation']
    if exact.get('creation_date'):
        from datetime import datetime, timezone
        dt = datetime.fromtimestamp(exact['creation_date'], tz=timezone.utc)
        others['AccountCreated'] = dt.strftime('%Y-%m-%d')
    if exact.get('location'):
        others['Location'] = exact['location']
    if exact.get('profile_image'):
        others['AvatarUrl'] = exact['profile_image']
    return make_result('stackoverflow', 'stackoverflow.com', exists=True, others=others)

async def mastodon_pivot(username: str, client: httpx.AsyncClient) -> Optional[dict]:
    if not _MASTODON_USERNAME_RE.fullmatch(username):
        return None
    try:
        r = await client.get('https://mastodon.social/api/v1/accounts/lookup', params={'acct': username}, headers={'User-Agent': random_user_agent(), 'Accept': 'application/json'})
    except Exception as exc:
        return make_result('mastodon', 'mastodon.social', error=True, others={'errorMessage': str(exc), 'pivotedFromUsername': username})
    if r.status_code == 404:
        return make_result('mastodon', 'mastodon.social', exists=False, others={'pivotedFromUsername': username})
    if r.status_code != 200:
        return make_result('mastodon', 'mastodon.social', error=True, others={'errorMessage': f'unexpected status {r.status_code}', 'pivotedFromUsername': username})
    try:
        data = r.json()
    except Exception:
        data = {}
    if not data.get('id'):
        return make_result('mastodon', 'mastodon.social', exists=False, others={'pivotedFromUsername': username})
    others = {'pivotedFromUsername': username, 'Username': data.get('username') or username, 'ProfileUrl': data.get('url') or f'https://mastodon.social/@{username}'}
    if data.get('display_name'):
        others['FullName'] = data['display_name']
    if data.get('note'):
        bio = re.sub('<[^>]+>', '', data['note'])
        others['Bio'] = bio[:140] + ('…' if len(bio) > 140 else '')
    if data.get('avatar'):
        others['AvatarUrl'] = data['avatar']
    if data.get('created_at'):
        others['AccountCreated'] = data['created_at'][:10]
    if data.get('followers_count') is not None:
        others['Followers'] = data['followers_count']
    return make_result('mastodon', 'mastodon.social', exists=True, others=others)
PIVOTS = (keybase_pivot, reddit_pivot, hackernews_pivot, twitch_pivot, stackoverflow_pivot, mastodon_pivot)
