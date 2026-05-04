from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def replit(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://replit.com',
        'Referer': 'https://replit.com/signup',
    }
    try:
        r = await client.post(
            'https://replit.com/graphql',
            json={
                'operationName': 'IsEmailAvailable',
                'variables': {'email': email},
                'query': 'query IsEmailAvailable($email: String!) { isEmailAvailable(email: $email) }',
            },
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('replit', 'replit.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('replit', 'replit.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    payload = (data.get('data') or {}) if isinstance(data, dict) else {}
    available = payload.get('isEmailAvailable')
    if available is True:
        out.append(make_result('replit', 'replit.com', exists=False))
    elif available is False:
        out.append(make_result('replit', 'replit.com', exists=True))
    else:
        out.append(make_result('replit', 'replit.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
