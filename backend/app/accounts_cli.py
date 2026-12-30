"""Account commands for the person who runs Dorood on this computer."""

from __future__ import annotations

import argparse
import asyncio
import getpass
import sys

from backend.app import accounts, app_lock, demo_account, existing_data
from backend.app.datadir import require_safe_data_dir
from backend.app.db import data_dir
from backend.app.envfile import load_env_file

RUNNING = "Dorood is running. Stop it first, then run this command again."


class Stop(Exception):
    pass


def _new_password() -> str:
    password = getpass.getpass("New password (at least 12 characters): ")
    if getpass.getpass("Type it again: ") != password:
        raise Stop("The passwords do not match. Nothing was changed.")
    return password


async def _reset_password(options: argparse.Namespace) -> None:
    if await accounts.find_account(options.email) is None:
        raise Stop("No account uses that email.")
    await accounts.reset_by_command(options.email, _new_password())
    print("Password changed. Log in with the new one. Every earlier login was ended.")


async def _assign_existing_data(options: argparse.Namespace) -> None:
    with app_lock.held_by_command():
        done = await existing_data.assign(options.email, options.replace)
    checked = done.checked
    print(f"Backup saved: {done.backup}")
    print(f"Checked: {checked.tables} tables, {checked.records} records, {checked.files} files. All match.")
    print(f"Your existing data now belongs to {accounts.clean_email(options.email)}.")
    print("The original files were not changed. After you check your account, you may delete:")
    print(f"  {data_dir() / 'laidoff.db'}")
    print(f"  {data_dir() / 'uploads'}")


async def _demo_create(_options: argparse.Namespace) -> None:
    if await demo_account.find() is not None:
        raise Stop("The demo account already exists. Use demo reset to restore it.")
    await demo_account.create(_new_password())
    print(f"Demo account ready. Log in as {demo_account.EMAIL}. The same password opens its journals.")


async def _demo_reset(_options: argparse.Namespace) -> None:
    with app_lock.held_by_command():
        if await demo_account.find() is None:
            raise Stop("There is no demo account yet. Use demo create.")
        await demo_account.reset(getpass.getpass("Demo password: "))
    print("The demo account is back to its starting content.")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m backend.app.accounts_cli", description=__doc__)
    commands = parser.add_subparsers(required=True, metavar="command")

    reset = commands.add_parser("reset-password", help="choose a new password for an account")
    reset.add_argument("email")
    reset.set_defaults(run=_reset_password)

    assign = commands.add_parser("assign-existing-data", help="move data from before accounts into an account")
    assign.add_argument("email")
    assign.add_argument("--replace", action="store_true", help="back up and replace the data the account already has")
    assign.set_defaults(run=_assign_existing_data)

    demo = commands.add_parser("demo", help="create or reset the demo account").add_subparsers(
        required=True, metavar="create|reset"
    )
    demo.add_parser("create", help="create it with made-up data").set_defaults(run=_demo_create)
    demo.add_parser("reset", help="restore the starting content").set_defaults(run=_demo_reset)
    return parser


async def _run(options: argparse.Namespace) -> None:
    await accounts.prepare()
    await options.run(options)


def main(arguments: list[str] | None = None) -> int:
    options = _parser().parse_args(arguments)
    load_env_file()
    require_safe_data_dir()
    try:
        asyncio.run(_run(options))
    except app_lock.AppIsRunning:
        print(RUNNING, file=sys.stderr)
        return 1
    except (Stop, existing_data.Stopped) as exc:
        print(exc, file=sys.stderr)
        return 1
    except accounts.AccountError as exc:
        print(exc.detail, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Nothing was changed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
