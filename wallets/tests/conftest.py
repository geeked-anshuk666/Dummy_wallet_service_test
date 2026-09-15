"""Shared test fixtures for the wallet service test suite."""
import pytest
from django.contrib.auth.models import User

from wallets.models import AssetType, Wallet


GOLD_COINS_ID = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
TREASURY_ID = '11111111-1111-1111-1111-111111111111'
BONUS_POOL_ID = '22222222-2222-2222-2222-222222222222'
REVENUE_ID = '33333333-3333-3333-3333-333333333333'
ALICE_WALLET_ID = '44444444-4444-4444-4444-444444444444'
BOB_WALLET_ID = '55555555-5555-5555-5555-555555555555'


@pytest.fixture
def seeded_db(db):
    """Run the seed migration data manually for test isolation."""
    gold, _ = AssetType.objects.get_or_create(id=GOLD_COINS_ID, defaults={'name': 'Gold Coins', 'symbol': 'GLD'})

    sys_treasury, _ = User.objects.get_or_create(username='system_treasury', defaults={'is_active': False})
    sys_bonus, _ = User.objects.get_or_create(username='system_bonus', defaults={'is_active': False})
    sys_revenue, _ = User.objects.get_or_create(username='system_revenue', defaults={'is_active': False})
    alice, _ = User.objects.get_or_create(username='alice')
    bob, _ = User.objects.get_or_create(username='bob')

    Wallet.objects.get_or_create(
        id=TREASURY_ID,
        defaults={'user': sys_treasury, 'asset_type': gold, 'balance': 10_000_000, 'is_system': True},
    )
    Wallet.objects.get_or_create(
        id=BONUS_POOL_ID,
        defaults={'user': sys_bonus, 'asset_type': gold, 'balance': 5_000_000, 'is_system': True},
    )
    Wallet.objects.get_or_create(
        id=REVENUE_ID,
        defaults={'user': sys_revenue, 'asset_type': gold, 'balance': 0, 'is_system': True},
    )
    Wallet.objects.get_or_create(
        id=ALICE_WALLET_ID,
        defaults={'user': alice, 'asset_type': gold, 'balance': 500, 'is_system': False},
    )
    Wallet.objects.get_or_create(
        id=BOB_WALLET_ID,
        defaults={'user': bob, 'asset_type': gold, 'balance': 200, 'is_system': False},
    )

    return {
        'gold': gold,
        'alice_wallet': Wallet.objects.get(id=ALICE_WALLET_ID),
        'bob_wallet': Wallet.objects.get(id=BOB_WALLET_ID),
    }
