from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def neocities(email, client, out):
    try:
        pre = await client.get('https://neocities.org/forgot', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('neocities', 'neocities.org', error=True, others={'errorMessage': str(exc)}))
        return
    csrf = ''
    body = pre.text or ''
    if 'name="csrf"' in body:
        try:
            csrf = body.split('name="csrf"', 1)[1].split('value="', 1)[1].split('"', 1)[0]
        except Exception:
            csrf = ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://neocities.org',
        'Referer': 'https://neocities.org/forgot',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://neocities.org/forgot',
            data={'email': email, 'csrf': csrf},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('neocities', 'neocities.org', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('neocities', 'neocities.org', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'we could not find' in body_lc or 'no account' in body_lc or 'no user' in body_lc or 'not found' in body_lc:
        out.append(make_result('neocities', 'neocities.org', exists=False))
    elif 'has been sent' in body_lc or 'check your email' in body_lc or 'reset link' in body_lc or 'will be emailed' in body_lc:
        out.append(make_result('neocities', 'neocities.org', exists=True))
    elif r.status_code == 200:
        out.append(make_result('neocities', 'neocities.org', error=True, others={'errorMessage': 'ambiguous neocities response'}))
    else:
        out.append(make_result('neocities', 'neocities.org', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
