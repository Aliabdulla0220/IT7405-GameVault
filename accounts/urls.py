from django.urls import path, re_path

from . import views

urlpatterns = [
    path("", views.account_list, name="account-list"),
    re_path(r"^(?P<pk>[0-9a-f]{24})/$", views.account_detail, name="account-detail"),
    re_path(r"^(?P<pk>[0-9a-f]{24})/buy/$", views.buy_account, name="account-buy"),
    re_path(r"^(?P<pk>[0-9a-f]{24})/refund/$", views.refund_account, name="account-refund"),
]
