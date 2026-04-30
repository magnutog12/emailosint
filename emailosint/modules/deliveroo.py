from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def deliveroo(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json', 'Origin': 'https://deliveroo.co.uk', 'Referer': 'https://deliveroo.co.uk/sign-up'}
    try:
        r = await client.post('https://api.deliveroo.com/orderapp/v1/check-email', json={'email': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('deliveroo', 'deliveroo.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('deliveroo', 'deliveroo.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if data.get('exists') is True or data.get('registered') is True:
        out.append(make_result('deliveroo', 'deliveroo.com', exists=True))
    elif data.get('exists') is False or r.status_code in (200, 404):
        out.append(make_result('deliveroo', 'deliveroo.com', exists=False))
    else:
        out.append(make_result('deliveroo', 'deliveroo.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
