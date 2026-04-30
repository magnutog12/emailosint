from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def ebay(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Origin': 'https://signin.ebay.com', 'Referer': 'https://signin.ebay.com/signin'}
    try:
        r = await client.post('https://signin.ebay.com/ws/eBayISAPI.dll', data={'action': 'checkUser', 'userid': email}, headers=headers)
    except Exception as exc:
        out.append(make_result('ebay', 'ebay.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('ebay', 'ebay.com', rateLimit=True))
        return
    body = (r.text or '').lower()
    if "we don't recognize" in body or "couldn't find" in body or 'no account' in body:
        out.append(make_result('ebay', 'ebay.com', exists=False))
    elif 'password' in body and 'sign in' in body:
        out.append(make_result('ebay', 'ebay.com', exists=True))
    else:
        out.append(make_result('ebay', 'ebay.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
