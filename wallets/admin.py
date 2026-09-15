from django.contrib import admin

from .models import AssetType, AuditLog, LedgerEntry, Wallet, WalletTransaction

admin.site.register(AssetType)
admin.site.register(Wallet)
admin.site.register(WalletTransaction)
admin.site.register(LedgerEntry)
admin.site.register(AuditLog)

