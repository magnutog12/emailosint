from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def huggingface(email, client, out):
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Origin': 'https://huggingface.co',
        'Referer': 'https://huggingface.co/login',
    }
    try:
        r = await client.post(
            'https://huggingface.co/api/login',
            json={'username': email, 'password': 'wrong-guess-do-not-match'},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('huggingface', 'huggingface.co', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('huggingface', 'huggingface.co', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    err = (data.get('error') or '').lower()
    if 'invalid credentials' in err or 'incorrect password' in err or 'password' in err:
        out.append(make_result('huggingface', 'huggingface.co', exists=True))
    elif 'no user found' in err or "doesn't exist" in err or 'not found' in err or 'unknown' in err:
        out.append(make_result('huggingface', 'huggingface.co', exists=False))
    elif r.status_code == 200:
        out.append(make_result('huggingface', 'huggingface.co', exists=True))
    else:
        out.append(make_result('huggingface', 'huggingface.co', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
