from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def facebook(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Accept-Language': 'en-US,en;q=0.9',
        'Origin': 'https://mbasic.facebook.com',
        'Referer': 'https://mbasic.facebook.com/login/identify/',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://mbasic.facebook.com/login/identify/?ctx=recover&search_attempts=0',
            data={'email': email, 'did_submit': 'Search'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('facebook', 'facebook.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('facebook', 'facebook.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'no search results' in body_lc or "we couldn't find your account" in body_lc or 'we couldn’t find your account' in body_lc or 'no account' in body_lc:
        out.append(make_result('facebook', 'facebook.com', exists=False))
    elif 'is this you' in body_lc or 'your account' in body_lc or 'recover-account' in body_lc or 'we found' in body_lc:
        others = {}
        if 'profile_pic' in body_lc or 'src="https://scontent' in body_lc:
            try:
                pic = r.text.split('img src="', 1)[1].split('"', 1)[0]
                if pic.startswith('http'):
                    others['AvatarUrl'] = pic
            except Exception:
                pass
        out.append(make_result('facebook', 'facebook.com', exists=True, others=others or None))
    else:
        out.append(make_result('facebook', 'facebook.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
