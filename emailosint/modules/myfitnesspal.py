from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def myfitnesspal(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://www.myfitnesspal.com',
        'Referer': 'https://www.myfitnesspal.com/account/forgot_password',
    }
    try:
        r = await client.post(
            'https://www.myfitnesspal.com/account/send_password_reset',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('myfitnesspal', 'myfitnesspal.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('myfitnesspal', 'myfitnesspal.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    try:
        data = r.json()
    except Exception:
        data = {}
    msg = (data.get('error') or data.get('message') or '').lower()
    if 'no user' in msg or 'not found' in msg or 'no account' in body_lc or "couldn't find" in body_lc or 'is not registered' in body_lc:
        out.append(make_result('myfitnesspal', 'myfitnesspal.com', exists=False))
    elif 'sent' in msg or 'check your email' in body_lc or 'reset link' in body_lc or r.status_code in (200, 201, 204):
        out.append(make_result('myfitnesspal', 'myfitnesspal.com', exists=True))
    else:
        out.append(make_result('myfitnesspal', 'myfitnesspal.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
