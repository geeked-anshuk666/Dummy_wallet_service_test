import pytest
from django.db.models import Sum

from wallets.models import LedgerEntry, Wallet
from wallets.services import bonus, spend, topup


ALICE_WALLET_ID = '44444444-4444-4444-4444-444444444444'
BOB_WALLET_ID = '55555555-5555-5555-5555-555555555555'
GOLD_COINS_ID = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'


@pytest.mark.django_db
class TestLedgerInvariants:
    def test_ledger_debit_equals_credit_sum(self, seeded_db):
        """Perform a sequence of mutations and verify total debit sum equals total credit sum."""
        topup(ALICE_WALLET_ID, 500, GOLD_COINS_ID, 'inv-topup-1')
        bonus(BOB_WALLET_ID, 200, GOLD_COINS_ID, 'inv-bonus-1')
        spend(ALICE_WALLET_ID, 150, GOLD_COINS_ID, 'inv-spend-1')
        spend(BOB_WALLET_ID, 50, GOLD_COINS_ID, 'inv-spend-2')

        total_debit = LedgerEntry.objects.filter(direction=LedgerEntry.DEBIT).aggregate(total=Sum('amount'))['total'] or 0
        total_credit = LedgerEntry.objects.filter(direction=LedgerEntry.CREDIT).aggregate(total=Sum('amount'))['total'] or 0

        assert total_debit == total_credit

    def test_system_wallet_sum_invariant(self, seeded_db):
        """Sum of all wallet balances across system and user accounts must remain constant."""
        initial_system_sum = Wallet.objects.aggregate(total=Sum('balance'))['total']

        topup(ALICE_WALLET_ID, 1000, GOLD_COINS_ID, 'inv-topup-2')
        spend(ALICE_WALLET_ID, 300, GOLD_COINS_ID, 'inv-spend-3')
        bonus(ALICE_WALLET_ID, 150, GOLD_COINS_ID, 'inv-bonus-2')

        final_system_sum = Wallet.objects.aggregate(total=Sum('balance'))['total']
        assert final_system_sum == initial_system_sum
