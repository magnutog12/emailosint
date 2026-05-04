from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def chess_com(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://www.chess.com',
        'Referer': 'https://www.chess.com/register',
    }
    try:
        r = await client.post(
            'https://www.chess.com/rpc/registration/email-exists',
            json={'email': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('chess_com', 'chess.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('chess_com', 'chess.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    body_lc = (r.text or '').lower()
    exists = data.get('exists') if isinstance(data, dict) else None
    if exists is True or '"exists":true' in body_lc or 'already' in body_lc:
        out.append(make_result('chess_com', 'chess.com', exists=True))
    elif exists is False or '"exists":false' in body_lc:
        out.append(make_result('chess_com', 'chess.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('chess_com', 'chess.com', exists=False))
    else:
        out.append(make_result('chess_com', 'chess.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
