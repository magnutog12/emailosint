from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def armurerieauxerre(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'X-Requested-With': 'XMLHttpRequest', 'Origin': 'https://www.armurerie-auxerre.com', 'Referer': 'https://www.armurerie-auxerre.com/connexion'}
    try:
        r = await client.post('https://www.armurerie-auxerre.com/index.php?controller=authentication&ajax=1&token=', data={'email': email, 'ajax': '1'}, headers=headers)
    except Exception as exc:
        out.append(make_result('armurerieauxerre', 'armurerie-auxerre.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('armurerieauxerre', 'armurerie-auxerre.com', rateLimit=True))
        return
    body = (r.text or '').lower()
    if 'already' in body or 'déjà' in body or 'existe' in body:
        out.append(make_result('armurerieauxerre', 'armurerie-auxerre.com', exists=True))
    elif r.status_code == 200:
        out.append(make_result('armurerieauxerre', 'armurerie-auxerre.com', exists=False))
    else:
        out.append(make_result('armurerieauxerre', 'armurerie-auxerre.com', error=True, others={'errorMessage': f'unexpected status {r.status_code}'}))
