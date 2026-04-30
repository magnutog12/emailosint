from __future__ import annotations
import argparse
import asyncio
import csv
import re
import sys
import time
from datetime import datetime
from emailosint import __version__
from emailosint.core import discover_modules, run_checks
_EMAIL_RE = re.compile('^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$')
_COLOR_CODES = {'green': 32, 'magenta': 35, 'yellow': 33, 'red': 31, 'cyan': 36}

def is_email(s: str) -> bool:
    return bool(_EMAIL_RE.fullmatch(s))

def colored(text: str, color: str, enabled: bool) -> str:
    if not enabled:
        return text
    return f'\x1b[{_COLOR_CODES[color]}m{text}\x1b[0m'
_OTHERS_HIDDEN = {'errorMessage'}

def _format_extra(r: dict) -> str:
    parts = []
    if r.get('emailrecovery'):
        parts.append(f"recovery: {r['emailrecovery']}")
    if r.get('phoneNumber'):
        parts.append(f"phone: {r['phoneNumber']}")
    others = r.get('others') or {}
    for key, value in others.items():
        if key in _OTHERS_HIDDEN or value in (None, ''):
            continue
        parts.append(f'{key}: {value}')
    return '  ' + ' / '.join(parts) if parts else ''

def print_results(out: list, args, email: str, start_time: float, n_modules: int) -> None:
    color = not args.no_color
    if not args.no_clear:
        print('\x1b[H\x1b[J', end='')
    bar = '*' * (len(email) + 6)
    print(bar)
    print(f'   {email}')
    print(bar)
    for r in out:
        if r['rateLimit'] and (not args.only_used):
            print(colored(f"[x] {r['domain']}", 'yellow', color))
        elif r['error'] and (not args.only_used):
            extra = ''
            others = r.get('others') or {}
            if 'errorMessage' in others:
                extra = f"  Error: {others['errorMessage']}"
            print(colored(f"[!] {r['domain']}{extra}", 'red', color))
        elif not r['exists'] and (not args.only_used):
            print(colored(f"[-] {r['domain']}", 'magenta', color))
        elif r['exists']:
            print(colored(f"[+] {r['domain']}{_format_extra(r)}", 'green', color))
    legend = colored('[+] used', 'green', color) + ', ' + colored('[-] not used', 'magenta', color) + ', ' + colored('[x] rate-limited', 'yellow', color) + ', ' + colored('[!] error', 'red', color)
    print()
    print(legend)
    elapsed = round(time.time() - start_time, 2)
    print(f'{n_modules} websites checked in {elapsed}s')

def export_csv(out: list, email: str) -> None:
    ts = round(datetime.now().timestamp())
    safe_email = email.replace('/', '_')
    fname = f'emailosint_{ts}_{safe_email}_results.csv'
    fields = ['name', 'domain', 'exists', 'rateLimit', 'error', 'emailrecovery', 'phoneNumber', 'others']
    with open(fname, 'w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in out:
            row = {k: r.get(k) for k in fields}
            row['others'] = '' if row['others'] is None else str(row['others'])
            writer.writerow(row)
    print(f'Results exported to {fname}')

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog='emailosint', description=f'emailosint v{__version__} — find which sites an email is registered on, without triggering password-reset emails.')
    p.add_argument('email', help='Target email address')
    p.add_argument('--only-used', action='store_true', help='Show only sites where the email is registered')
    p.add_argument('--no-color', action='store_true', help='Disable colored output')
    p.add_argument('--no-clear', action='store_true', help='Do not clear the terminal before showing results')
    p.add_argument('-NP', '--no-password-recovery', action='store_true', help='Skip modules that require a password-recovery flow')
    p.add_argument('-C', '--csv', dest='csv_output', action='store_true', help='Write results to CSV in the current directory')
    p.add_argument('-T', '--timeout', type=float, default=10.0, help='Per-request timeout in seconds (default: 10)')
    p.add_argument('-c', '--concurrency', type=int, default=30, help='Max in-flight HTTP requests (default: 30)')
    p.add_argument('--no-progress', action='store_true', help='Hide progress bar')
    p.add_argument('-v', '--version', action='version', version=f'emailosint {__version__}')
    return p

def _make_progress(total: int, enabled: bool):
    state = {'done': 0}

    def tick():
        state['done'] += 1
        if not enabled:
            return
        done = state['done']
        width = 30
        filled = int(width * done / total) if total else 0
        bar = '#' * filled + '-' * (width - filled)
        end = '\n' if done == total else ''
        print(f'\r[{bar}] {done}/{total}', end=end, flush=True)
    return tick

async def _run(args) -> None:
    funcs = discover_modules(skip_password_recovery=args.no_password_recovery)
    if not funcs:
        sys.exit('[-] No site modules discovered.')
    progress = _make_progress(len(funcs), enabled=not args.no_progress)
    start = time.time()
    out = await run_checks(args.email, funcs, timeout=args.timeout, concurrency=args.concurrency, on_progress=progress)
    print_results(out, args, args.email, start, len(funcs))
    if args.csv_output:
        export_csv(out, args.email)

def main() -> None:
    args = build_parser().parse_args()
    if not is_email(args.email):
        sys.exit('[-] Please provide a valid email address. Example: emailosint user@example.com')
    try:
        asyncio.run(_run(args))
    except KeyboardInterrupt:
        sys.exit('\nInterrupted')
