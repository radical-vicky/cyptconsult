from django.contrib import admin
from .models import PaymentTransaction

class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'payment_type', 'amount', 'currency', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'payment_method', 'payment_type')
    search_fields = ('user__email', 'transaction_id', 'mpesa_receipt')
    readonly_fields = ('created_at', 'completed_at', 'transaction_id')

admin.site.register(PaymentTransaction, PaymentTransactionAdmin)