from __future__ import annotations
import asyncio
import importlib
import inspect
import pkgutil
from typing import Any, Awaitable, Callable, Iterable, Optional
import httpx
ModuleFn = Callable[[str, httpx.AsyncClient, list], Awaitable[None]]
_RECOVERY_HEAVY: set[str] = {'adobe', 'samsung', 'mail_ru', 'odnoklassniki'}

def make_result(name: str, domain: str, **overrides: Any) -> dict:
    base = {'name': name, 'domain': domain, 'rateLimit': False, 'exists': False, 'emailrecovery': None, 'phoneNumber': None, 'others': None, 'error': False}
    base.update(overrides)
    return base

def discover_modules(skip_password_recovery: bool=False) -> list[ModuleFn]:
    from emailosint import modules as modules_pkg
    funcs: list[ModuleFn] = []
    for _finder, mod_name, is_pkg in pkgutil.walk_packages(modules_pkg.__path__):
        if is_pkg or mod_name.startswith('_'):
            continue
        if skip_password_recovery and mod_name in _RECOVERY_HEAVY:
            continue
        full = f'{modules_pkg.__name__}.{mod_name}'
        mod = importlib.import_module(full)
        fn = getattr(mod, mod_name, None)
        if fn is None or not inspect.iscoroutinefunction(fn):
            continue
        funcs.append(fn)
    funcs.sort(key=lambda f: f.__name__)
    return funcs

async def _run_one(fn: ModuleFn, email: str, client: httpx.AsyncClient, out: list, sem: asyncio.Semaphore, on_progress: Optional[Callable[[], None]]) -> None:
    async with sem:
        try:
            await fn(email, client, out)
        except Exception as exc:
            name = fn.__name__
            out.append(make_result(name, name, error=True, others={'errorMessage': f'{type(exc).__name__}: {exc}'}))
        finally:
            if on_progress is not None:
                on_progress()

async def _run_pivots(out: list, client: httpx.AsyncClient) -> None:
    from emailosint._pivots import PIVOTS
    usernames: set[str] = set()
    for r in out:
        if not r.get('exists'):
            continue
        others = r.get('others') or {}
        u = others.get('Username')
        if u and isinstance(u, str):
            usernames.add(u)
    if not usernames:
        return
    tasks = []
    for username in usernames:
        for pivot in PIVOTS:
            tasks.append(pivot(username, client))
    pivot_results = await asyncio.gather(*tasks, return_exceptions=True)
    for r in pivot_results:
        if isinstance(r, dict):
            out.append(r)

async def run_checks(email: str, funcs: Iterable[ModuleFn], *, timeout: float=10.0, concurrency: int=30, on_progress: Optional[Callable[[], None]]=None) -> list[dict]:
    out: list[dict] = []
    sem = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_connections=concurrency * 2, max_keepalive_connections=concurrency)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, limits=limits) as client:
        await asyncio.gather(*[_run_one(fn, email, client, out, sem, on_progress) for fn in funcs])
        await _run_pivots(out, client)
    out.sort(key=lambda r: r['name'])
    return out
