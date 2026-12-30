"""The demo account, for recording. It exists only after `demo create`."""

from __future__ import annotations

import shutil
from datetime import date

from backend.app import accounts, demo_data, user_folder
from backend.app.current_user import as_user

EMAIL = demo_data.EMAIL
WRONG_PASSWORD = "That is not the demo password. Nothing was changed."


async def find() -> accounts.Account | None:
    return next((account for account in await accounts.list_accounts() if account.is_demo), None)


async def create(password: str) -> None:
    account = await accounts.create_account(EMAIL, password, is_demo=True)
    await _rebuild(account, password)


async def reset(password: str) -> None:
    account = await find()
    # The journals are locked with the same password, so it has to be the right one
    if account is None or not await accounts.password_is_right(account.email, password):
        raise accounts.AccountError(400, WRONG_PASSWORD)
    await _rebuild(account, password)


async def _rebuild(account: accounts.Account, password: str) -> None:
    user_folder.start_building(account.id)
    try:
        with as_user(account.id, is_demo=True, building=True):
            await demo_data.fill(date.today(), password)
    except BaseException:
        user_folder.stop_building(account.id)
        raise
    earlier = user_folder.swap_in(account.id)
    if earlier is not None:
        shutil.rmtree(earlier)  # Only made-up demo data
