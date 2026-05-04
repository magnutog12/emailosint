from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def hackthebox(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://account.hackthebox.com',
        'Referer': 'https://account.hackthebox.com/forgot-password',
    }
    try:
        r = await client.post(
            'https://account.hackthebox.com/api/v1/auth/forgot-password',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('hackthebox', 'hackthebox.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('hackthebox', 'hackthebox.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    msg = (data.get('message') or '').lower()
    if r.status_code == 200 or 'reset link' in msg or 'sent' in msg or 'check your email' in body_lc:
        out.append(make_result('hackthebox', 'hackthebox.com', exists=True))
    elif r.status_code in (404, 422) or 'not found' in body_lc or 'no user' in body_lc or "doesn't exist" in body_lc:
        out.append(make_result('hackthebox', 'hackthebox.com', exists=False))
    else:
        out.append(make_result('hackthebox', 'hackthebox.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
