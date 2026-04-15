import os
from pathlib import Path

import bittensor as bt

WALLETS_FILE = Path(__file__).resolve().parent / "wallets.txt"

# btcli wallet transfer --amount 0.05 --wallet.name dim_wallet --destination ... --network test

# For non-interactive runs, set once in the shell (pick your own variable name):
#   export BT_WALLET_PASSWORD='...'
# Or pass password= explicitly (avoid hardcoding in files).


def load_destination_ss58s(path: Path | str = WALLETS_FILE) -> list[str]:
    """One SS58 address per line; empty lines and # comments skipped."""
    p = Path(path)
    lines = p.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    for line in lines:
        s = line.split("#", 1)[0].strip()
        if s:
            out.append(s)
    return out


def _unlock_coldkey(wallet: bt.Wallet, password: str | None) -> None:
    """Decrypt coldkey once. Interactive prompt if password is None."""
    if password is not None:
        wallet.get_coldkey(password=password)
    else:
        wallet.unlock_coldkey()


def transfer_tao(
    wallet_name,
    destination_address,
    amount_tao,
    *,
    network: str = "test",
    password: str | None = None,
):
    subtensor = bt.Subtensor(network=network)
    wallet = bt.Wallet(name=wallet_name)
    _unlock_coldkey(wallet, password)

    response = subtensor.transfer(
        wallet=wallet,
        destination_ss58=destination_address,
        amount=bt.Balance.from_tao(amount_tao),
        wait_for_inclusion=True,
        wait_for_finalization=True,
    )

    if response.success:
        print(f"Successfully transferred {amount_tao} TAO to {destination_address}")
    else:
        print(f"Transfer failed: {response.message or response.error}")


def transfer_tao_batch(
    wallet_name: str,
    destinations: list[str],
    amount_tao: float,
    *,
    network: str = "test",
    password: str | None = None,
):
    """
    One Subtensor, one Wallet, one unlock — suitable for many destinations.
    password: pass a string, or set os.environ['BT_WALLET_PASSWORD'], or None for a single interactive prompt.
    """
    if password is None:
        password = os.environ.get("BT_WALLET_PASSWORD")

    subtensor = bt.Subtensor(network=network)
    wallet = bt.Wallet(name=wallet_name)
    _unlock_coldkey(wallet, password)

    for destination_address in destinations:
        response = subtensor.transfer(
            wallet=wallet,
            destination_ss58=destination_address,
            amount=bt.Balance.from_tao(amount_tao),
            wait_for_inclusion=True,
            wait_for_finalization=True,
        )
        if response.success:
            print(f"OK {amount_tao} TAO -> {destination_address}")
        else:
            print(f"FAIL {destination_address}: {response.message or response.error}")


if __name__ == "__main__":
    destinations = load_destination_ss58s()
    if not destinations:
        raise SystemExit(f"No addresses in {WALLETS_FILE}")

    transfer_tao_batch(
        "dim_wallet",
        destinations,
        0.05,
        # password=os.environ.get("BT_WALLET_PASSWORD"),
    )
