from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def zoho(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://accounts.zoho.com',
        'Referer': 'https://accounts.zoho.com/signin',
    }
    try:
        r = await client.post(
            'https://accounts.zoho.com/signin/v2/lookup',
            data={'LOGIN_ID': email, 'mode': 'primary', 'cli_time': '0', 'servicename': 'AaaServer'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('zoho', 'zoho.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('zoho', 'zoho.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    status_code = data.get('status_code')
    body_lc = (r.text or '').lower()
    if status_code == 201 or 'user_not_exist' in body_lc or 'no account' in body_lc:
        out.append(make_result('zoho', 'zoho.com', exists=False))
    elif status_code in (200, 600) or '"login_id"' in body_lc or 'pwd' in body_lc:
        others = {}
        lookup = data.get('lookup') or {}
        if isinstance(lookup, dict):
            if lookup.get('full_name'):
                others['FullName'] = lookup['full_name']
            if lookup.get('first_name'):
                others.setdefault('FullName', lookup['first_name'])
        out.append(make_result('zoho', 'zoho.com', exists=True, others=others or None))
    else:
        out.append(make_result('zoho', 'zoho.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
