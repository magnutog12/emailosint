from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def qiita(email, client, out):
    try:
        pre = await client.get('https://qiita.com/password_reset/new', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('qiita', 'qiita.com', error=True, others={'errorMessage': str(exc)}))
        return
    csrf = ''
    body = pre.text or ''
    marker = 'name="csrf-token" content="'
    if marker in body:
        try:
            csrf = body.split(marker, 1)[1].split('"', 1)[0]
        except Exception:
            csrf = ''
    auth = ''
    if 'name="authenticity_token"' in body:
        try:
            auth = body.split('name="authenticity_token"', 1)[1].split('value="', 1)[1].split('"', 1)[0]
        except Exception:
            auth = ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'text/html',
        'X-CSRF-Token': csrf,
        'Origin': 'https://qiita.com',
        'Referer': 'https://qiita.com/password_reset/new',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    try:
        r = await client.post(
            'https://qiita.com/password_reset',
            data={'email': email, 'authenticity_token': auth or csrf},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('qiita', 'qiita.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('qiita', 'qiita.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    if 'メールアドレスが見つかりません' in r.text or 'not found' in body_lc or 'no user' in body_lc:
        out.append(make_result('qiita', 'qiita.com', exists=False))
    elif 'メールを送信しました' in r.text or 'sent' in body_lc or 'check your email' in body_lc or r.status_code in (302, 200):
        out.append(make_result('qiita', 'qiita.com', exists=True))
    else:
        out.append(make_result('qiita', 'qiita.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
