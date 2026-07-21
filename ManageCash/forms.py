from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import AddCash, Expense

User = get_user_model()


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class LoginForm(BootstrapFormMixin, forms.Form):
    username_or_email = forms.CharField(label="Username or Email")
    password = forms.CharField(widget=forms.PasswordInput)


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']


DATETIME_LOCAL_FORMAT = '%Y-%m-%dT%H:%M'


class AddCashForm(BootstrapFormMixin, forms.ModelForm):
    datetime = forms.DateTimeField(
        input_formats=[DATETIME_LOCAL_FORMAT],
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local'}, format=DATETIME_LOCAL_FORMAT
        ),
    )

    class Meta:
        model = AddCash
        fields = ['source', 'amount', 'datetime', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class ExpenseForm(BootstrapFormMixin, forms.ModelForm):
    datetime = forms.DateTimeField(
        input_formats=[DATETIME_LOCAL_FORMAT],
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local'}, format=DATETIME_LOCAL_FORMAT
        ),
    )

    class Meta:
        model = Expense
        fields = ['description', 'amount', 'datetime']
