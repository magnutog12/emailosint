from emailosint.core import make_result
from emailosint.useragents import random_user_agent

async def office365(email, client, out):
    headers = {'User-Agent': random_user_agent(), 'Accept': 'application/json', 'Content-Type': 'application/json; charset=UTF-8', 'Origin': 'https://login.microsoftonline.com', 'Referer': 'https://login.microsoftonline.com/'}
    payload = {'username': email, 'isOtherIdpSupported': True, 'checkPhones': False, 'isRemoteNGCSupported': True, 'isCookieBannerShown': False, 'isFidoSupported': True, 'originalRequest': '', 'country': 'US', 'forceotclogin': False, 'isExternalFederationDisallowed': False, 'isRemoteConnectSupported': False, 'federationFlags': 0, 'isSignup': False, 'flowToken': '', 'isAccessPassSupported': True}
    try:
        r = await client.post('https://login.microsoftonline.com/common/GetCredentialType', json=payload, headers=headers)
    except Exception as exc:
        out.append(make_result('office365', 'office365.com', error=True, others={'errorMessage': str(exc)}))
        return
    if r.status_code == 429:
        out.append(make_result('office365', 'office365.com', rateLimit=True))
        return
    try:
        data = r.json()
    except Exception:
        data = {}
    if_exists = data.get('IfExistsResult')
    throttle = data.get('ThrottleStatus')
    if throttle == 1 or if_exists == 5:
        out.append(make_result('office365', 'office365.com', rateLimit=True))
    elif if_exists == 0:
        out.append(make_result('office365', 'office365.com', exists=True))
    elif if_exists == 1:
        out.append(make_result('office365', 'office365.com', exists=False))
    elif if_exists == 6:
        out.append(make_result('office365', 'office365.com', error=True, others={'errorMessage': 'Microsoft generic error'}))
    else:
        out.append(make_result('office365', 'office365.com', error=True, others={'errorMessage': f'unexpected response ({r.status_code})'}))
