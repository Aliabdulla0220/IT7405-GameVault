from django.contrib import admin

from .models import Account


admin.site.site_header = "GameVault Administration"
admin.site.site_title = "GameVault Admin"
admin.site.index_title = "Manage gaming accounts"


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "price", "is_sold", "listed_at")
    list_filter = ("is_sold",)
    search_fields = ("name", "email")
