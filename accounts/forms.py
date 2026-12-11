from django import forms


class BuyForm(forms.Form):
    buyer_email = forms.EmailField(
        label="Your email",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "you@example.com",
                "autocomplete": "email",
            }
        ),
    )
