import re

from django.conf import settings
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from pymongo import MongoClient

from .forms import BuyForm
from .models import Account


def _find_account(pk):
    """Return the account with this ObjectId, or None if it is missing."""
    try:
        return Account.objects.get(pk=pk)
    except Account.DoesNotExist:
        return None


def _search_accounts(term):
    """Search name, email and games with a case-insensitive MongoDB regex."""
    db = settings.DATABASES["default"]
    client = MongoClient(db["HOST"])
    try:
        collection = client[db["NAME"]]["accounts_account"]
        pattern = re.escape(term)
        cursor = collection.find(
            {
                "$or": [
                    {"name": {"$regex": pattern, "$options": "i"}},
                    {"email": {"$regex": pattern, "$options": "i"}},
                    {"games": {"$regex": pattern, "$options": "i"}},
                ]
            }
        )
        ids = [document["_id"] for document in cursor]
    finally:
        client.close()

    if not ids:
        return []

    accounts = list(Account.objects.filter(pk__in=ids))
    position = {pk: index for index, pk in enumerate(ids)}
    accounts.sort(key=lambda account: position[account.pk])
    return accounts


def account_list(request):
    query = request.GET.get("q", "").strip()
    if query:
        accounts = _search_accounts(query)
    else:
        accounts = list(Account.objects.order_by("-listed_at"))
    return render(
        request,
        "accounts/account_list.html",
        {"accounts": accounts, "query": query},
    )


def account_detail(request, pk):
    account = _find_account(pk)
    if account is None:
        return HttpResponse("Account not found.", status=404)
    return render(
        request,
        "accounts/account_detail.html",
        {"account": account, "form": BuyForm()},
    )


def buy_account(request, pk):
    if request.method != "POST":
        return HttpResponse("Method not allowed.", status=405)

    account = _find_account(pk)
    if account is None:
        return HttpResponse("Account not found.", status=404)
    if account.is_sold:
        messages.error(request, "That account has already been sold.")
        return redirect("account-detail", pk=account.pk)

    form = BuyForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Enter a valid email address to complete the purchase.")
        return redirect("account-detail", pk=account.pk)

    account.is_sold = True
    account.buyer_email = form.cleaned_data["buyer_email"]
    account.purchased_at = timezone.now()
    account.save()
    messages.success(
        request,
        f"You bought {account.name}. Your receipt was sent to {account.buyer_email}.",
    )
    return redirect("account-detail", pk=account.pk)


def refund_account(request, pk):
    if request.method != "POST":
        return HttpResponse("Method not allowed.", status=405)

    account = _find_account(pk)
    if account is None:
        return HttpResponse("Account not found.", status=404)
    if not account.is_sold:
        messages.error(request, "That account is not sold, so it cannot be refunded.")
        return redirect("account-detail", pk=account.pk)

    account.is_sold = False
    account.buyer_email = ""
    account.purchased_at = None
    account.save()
    messages.success(request, f"The purchase of {account.name} was refunded.")
    return redirect("account-detail", pk=account.pk)
