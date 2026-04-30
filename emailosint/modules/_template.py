"""Template for adding a new site module.

To add a new site:

1. Copy this file to ``emailosint/modules/<sitename>.py`` (no leading underscore).
2. Rename the async function to match the filename: ``async def <sitename>(...)``.
3. Pick an endpoint that reveals account existence WITHOUT triggering an email
   to the target. Good candidates, in priority order:

       a) Signup / "is this email available" endpoints — the safest. They
          report "email already in use" without sending mail.
       b) Pre-flight stages of password-recovery flows that *validate* the
          email but only send mail on a follow-up call. Stop after stage 1.
       c) Public profile/avatar lookups keyed on email hash (e.g. Gravatar).

   Avoid endpoints that send a reset email synchronously on the first call.

4. Append a single result dict to ``out`` using ``make_result``. Set:
   - ``exists``: True if account confirmed, False otherwise.
   - ``rateLimit``: True if HTTP 429 or equivalent.
   - ``error``: True only for unexpected failures (network, parse).
   - ``emailrecovery`` / ``phoneNumber``: any partial info the response leaks.
   - ``others``: dict for additional findings (FullName, account creation date).
"""

from emailosint.core import make_result
from emailosint.useragents import random_user_agent


async def _template(email, client, out):  # rename to match the filename
    headers = {"User-Agent": random_user_agent()}
    try:
        r = await client.post(
            "https://example.com/api/check-email",
            json={"email": email},
            headers=headers,
        )
    except Exception as exc:
        out.append(
            make_result(
                "_template",
                "example.com",
                error=True,
                others={"errorMessage": str(exc)},
            )
        )
        return

    if r.status_code == 429:
        out.append(make_result("_template", "example.com", rateLimit=True))
        return

    if r.status_code == 200 and r.json().get("taken") is True:
        out.append(make_result("_template", "example.com", exists=True))
    elif r.status_code == 200:
        out.append(make_result("_template", "example.com", exists=False))
    else:
        out.append(
            make_result(
                "_template",
                "example.com",
                error=True,
                others={"errorMessage": f"unexpected status {r.status_code}"},
            )
        )
