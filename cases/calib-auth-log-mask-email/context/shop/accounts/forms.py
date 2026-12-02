# Context file (outside the diff): shop/accounts/forms.py (excerpt, unchanged by this MR)
from django import forms


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, strip=False)


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField()
