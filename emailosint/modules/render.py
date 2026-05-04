from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def render(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://dashboard.render.com',
        'Referer': 'https://dashboard.render.com/login',
    }
    try:
        r = await client.post(
            'https://api.render.com/graphql',
            json={
                'operationName': 'forgotPassword',
                'variables': {'email': email},
                'query': 'mutation forgotPassword($email: String!) { forgotPassword(email: $email) }',
            },
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('render', 'render.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('render', 'render.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    errors = data.get('errors') or []
    error_msg = ''
    if isinstance(errors, list) and errors:
        error_msg = (errors[0].get('message') or '').lower()
    body_lc = (r.text or '').lower()
    if 'no user' in error_msg or 'not found' in error_msg or 'no account' in body_lc or "doesn't exist" in body_lc:
        out.append(make_result('render', 'render.com', exists=False))
    elif r.status_code == 200 and not errors:
        out.append(make_result('render', 'render.com', exists=True))
    elif 'invalid' in error_msg and 'email' in error_msg:
        out.append(make_result('render', 'render.com', error=True, others={'errorMessage': 'render rejected email format'}))
    else:
        out.append(make_result('render', 'render.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
