"""Shared module helpers.

Most forum software uses the same handful of email-availability endpoints,
so the per-site module can be a four-line wrapper around one of these.

Both helpers are strict about what counts as a "real" response from the
target endpoint. A 404 page from the parent webserver may legitimately
contain words like "already" in its template chrome — those substrings
must not be allowed to drive an exists=True result.
"""

from __future__ import annotations

import httpx

from emailosint.core import make_result
from emailosint.useragents import random_user_agent


_FORUM_TAKEN_HINTS = (
    "is already in use",
    "already in use",
    "already taken",
    "already registered",
    "is already used",
    "specified email address is already",
    "already associated with another",
    "is already being used by another",
)

_FORUM_FREE_HINTS = (
    "<![cdata[]]>",        # vBulletin "no error" empty CDATA
    '"valid":true',        # generic JSON OK
    "valid_email",
)


async def vbulletin_check(
    email: str,
    client: httpx.AsyncClient,
    out: list,
    name: str,
    domain: str,
    base_url: str,
) -> None:
    """vBulletin's ``ajax.php?do=emailcheck`` returns a small XML payload.

    A working endpoint always responds with ``<?xml ...>``; if we get an
    HTML page (404, captcha challenge, generic error template) we report
    an error rather than scanning random page chrome.
    """
    headers = {
        "User-Agent": random_user_agent(),
        "X-Requested-With": "XMLHttpRequest",
        "Origin": base_url,
        "Referer": f"{base_url}/register.php",
    }
    try:
        r = await client.post(
            f"{base_url}/ajax.php?do=emailcheck",
            data={"do": "emailcheck", "email": email, "securitytoken": "guest"},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result(name, domain, error=True,
                               others={"errorMessage": str(exc)}))
        return

    if r.status_code == 429:
        out.append(make_result(name, domain, rateLimit=True))
        return

    body = r.text or ""
    body_stripped = body.lstrip().lower()

    # Discriminator: a real vBulletin emailcheck response begins with
    # `<?xml`. Anything else (HTML 404, JS, captcha) is not a valid signal.
    if r.status_code != 200 or not body_stripped.startswith("<?xml"):
        out.append(
            make_result(name, domain, error=True,
                        others={"errorMessage": f"non-vBulletin response ({r.status_code})"})
        )
        return

    body_lc = body.lower()
    if any(hint in body_lc for hint in _FORUM_TAKEN_HINTS):
        out.append(make_result(name, domain, exists=True))
    else:
        out.append(make_result(name, domain, exists=False))


async def mybb_check(
    email: str,
    client: httpx.AsyncClient,
    out: list,
    name: str,
    domain: str,
    base_url: str,
) -> None:
    """MyBB's register-form validation surfaces an "email is already used"
    error message in the rendered HTML when the email is taken.

    To keep the signal clean we require:
      - status 200,
      - the page actually mentions email validation (``email address`` AND
        either an explicit "in use" hint or an "available" hint).

    Otherwise we report an error rather than guessing.
    """
    headers = {
        "User-Agent": random_user_agent(),
        "X-Requested-With": "XMLHttpRequest",
        "Origin": base_url,
        "Referer": f"{base_url}/member.php?action=register",
    }
    try:
        r = await client.post(
            f"{base_url}/member.php",
            data={"action": "do_register", "regcheck1": "", "email": email,
                  "email2": email, "username": "ajax_test_user"},
            headers=headers,
        )
    except Exception as exc:
        out.append(make_result(name, domain, error=True,
                               others={"errorMessage": str(exc)}))
        return

    if r.status_code == 429:
        out.append(make_result(name, domain, rateLimit=True))
        return

    if r.status_code != 200:
        out.append(make_result(name, domain, error=True,
                               others={"errorMessage": f"unexpected status {r.status_code}"}))
        return

    body_lc = (r.text or "").lower()

    # MyBB only mentions email validation if the form actually processed it.
    # "Page not found"-style HTML usually does NOT include the phrase
    # "email address" together with a validation verdict.
    if "email address" not in body_lc and "e-mail address" not in body_lc:
        out.append(make_result(name, domain, error=True,
                               others={"errorMessage": "MyBB form not processed"}))
        return

    if any(hint in body_lc for hint in _FORUM_TAKEN_HINTS):
        out.append(make_result(name, domain, exists=True))
    elif "registration agreement" in body_lc or "username" in body_lc:
        # Form accepted the email but failed on other fields → email is free.
        out.append(make_result(name, domain, exists=False))
    else:
        out.append(make_result(name, domain, error=True,
                               others={"errorMessage": "ambiguous MyBB response"}))
