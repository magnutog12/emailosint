from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def eventbrite(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.eventbrite.com',
        'Referer': 'https://www.eventbrite.com/signin/',
    }
    try:
        r = await client.post(
            'https://www.eventbrite.com/api/v3/users/lookup/',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('eventbrite', 'eventbrite.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('eventbrite', 'eventbrite.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if r.status_code == 200 and (data.get('user_exists') is True or data.get('exists') is True or data.get('login_methods')):
        others = {}
        if data.get('login_methods'):
            others['LoginMethods'] = ', '.join(data['login_methods']) if isinstance(data['login_methods'], list) else str(data['login_methods'])
        out.append(make_result('eventbrite', 'eventbrite.com', exists=True, others=others or None))
    elif r.status_code == 200 and (data.get('user_exists') is False or data.get('exists') is False):
        out.append(make_result('eventbrite', 'eventbrite.com', exists=False))
    elif r.status_code == 404:
        out.append(make_result('eventbrite', 'eventbrite.com', exists=False))
    else:
        out.append(make_result('eventbrite', 'eventbrite.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
