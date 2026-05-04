from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def leetcode(email, client, out):
    try:
        pre = await client.get('https://leetcode.com/accounts/login/', headers={'User-Agent': random_user_agent()})
    except Exception as exc:
        out.append(make_result('leetcode', 'leetcode.com', error=True, others={'errorMessage': str(exc)}))
        return
    csrftoken = pre.cookies.get('csrftoken') or ''
    headers = {
        'User-Agent': random_user_agent(),
        'Accept': 'application/json',
        'X-CSRFToken': csrftoken,
        'X-Requested-With': 'XMLHttpRequest',
        'Origin': 'https://leetcode.com',
        'Referer': 'https://leetcode.com/accounts/password/reset/',
    }
    try:
        r = await client.post(
            'https://leetcode.com/accounts/password/reset/',
            data={'csrfmiddlewaretoken': csrftoken, 'login': email},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result('leetcode', 'leetcode.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('leetcode', 'leetcode.com', rateLimit=True))
        return
    body_lc = (r.text or '').lower()
    final_url = str(r.url).lower()
    if 'reset/done' in final_url or 'we have sent you' in body_lc or 'check your email' in body_lc or 'instructions to reset' in body_lc:
        out.append(make_result('leetcode', 'leetcode.com', exists=True))
    elif 'no account' in body_lc or 'not associated with' in body_lc or 'is not registered' in body_lc or "doesn't exist" in body_lc:
        out.append(make_result('leetcode', 'leetcode.com', exists=False))
    elif r.status_code == 200:
        out.append(make_result('leetcode', 'leetcode.com', error=True, others={'errorMessage': 'ambiguous leetcode response'}))
    else:
        out.append(make_result('leetcode', 'leetcode.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
