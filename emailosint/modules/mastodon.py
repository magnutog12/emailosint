from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def mastodon(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://mastodon.social',
        'Referer': 'https://mastodon.social/auth/password/new',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        pre = await client.get('https://mastodon.social/auth/password/new', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('mastodon', 'mastodon.social', error=True, others={'errorMessage': str(exc)}))
        return
    csrf = ''
    body = pre.text or ''
    if 'name="authenticity_token"' in body:
        try:
            csrf = body.split('name="authenticity_token"', 1)[1].split('value="', 1)[1].split('"', 1)[0]
        except Exception:
            csrf = ''
    try:
        r = await client.post(
            'https://mastodon.social/auth/password',
            data={'user[email]': email, 'authenticity_token': csrf, 'commit': 'Reset password'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('mastodon', 'mastodon.social', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('mastodon', 'mastodon.social', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'not found' in body_lc or 'no account' in body_lc or "couldn't find" in body_lc or 'is not registered' in body_lc:
        out.append(make_result('mastodon', 'mastodon.social', exists=False))
    elif 'reset password instructions' in body_lc or 'will receive an email' in body_lc or 'check your email' in body_lc or r.status_code in (200, 302):
        out.append(make_result('mastodon', 'mastodon.social', exists=True))
    else:
        out.append(make_result('mastodon', 'mastodon.social', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
