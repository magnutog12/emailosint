from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def naturabuy(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml',
        'Origin': 'https://www.naturabuy.fr',
        'Referer': 'https://www.naturabuy.fr/forgottenPassword.php',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://www.naturabuy.fr/forgottenPassword.php',
            data={'email': email, 'submit': 'Envoyer'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('naturabuy', 'naturabuy.fr', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('naturabuy', 'naturabuy.fr', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'aucun compte' in body_lc or 'no account' in body_lc or "n'existe pas" in body_lc or 'inconnu' in body_lc:
        out.append(make_result('naturabuy', 'naturabuy.fr', exists=False))
    elif 'envoyé' in body_lc or 'sent' in body_lc or 'reçu' in body_lc or 'check your' in body_lc:
        out.append(make_result('naturabuy', 'naturabuy.fr', exists=True))
    else:
        out.append(make_result('naturabuy', 'naturabuy.fr', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
