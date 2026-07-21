from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AddCashForm, ExpenseForm, LoginForm, ProfileForm, RegisterForm
from .models import AddCash, Expense


def register_view(request):
    if request.user.is_authenticated:
        return redirect('ManageCash:dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='ManageCash.authentication.EmailOrUsernameModelBackend')
            messages.success(request, "Account created successfully.")
            return redirect('ManageCash:dashboard')
    else:
        form = RegisterForm()
    return render(request, 'ManageCash/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('ManageCash:dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username_or_email'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                return redirect('ManageCash:dashboard')
            form.add_error(None, "Invalid username/email or password.")
    else:
        form = LoginForm()
    return render(request, 'ManageCash/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('ManageCash:login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect('ManageCash:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'ManageCash/profile.html', {'form': form})


@login_required
def dashboard_view(request):
    cash_total = AddCash.objects.filter(user=request.user).aggregate(total=Sum('amount'))['total'] or 0
    expense_total = Expense.objects.filter(user=request.user).aggregate(total=Sum('amount'))['total'] or 0
    balance = cash_total - expense_total

    cash_entries = [
        {'type': 'Income', 'obj': c, 'datetime': c.datetime}
        for c in AddCash.objects.filter(user=request.user)
    ]
    expense_entries = [
        {'type': 'Expense', 'obj': e, 'datetime': e.datetime}
        for e in Expense.objects.filter(user=request.user)
    ]
    recent = sorted(cash_entries + expense_entries, key=lambda x: x['datetime'], reverse=True)[:10]

    return render(request, 'ManageCash/dashboard.html', {
        'cash_total': cash_total,
        'expense_total': expense_total,
        'balance': balance,
        'recent': recent,
    })


@login_required
def add_cash_view(request):
    form = AddCashForm(request.POST or None, initial={'datetime': timezone.now()})
    if request.method == 'POST' and form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        messages.success(request, "Cash entry added.")
        return redirect('ManageCash:dashboard')
    return render(request, 'ManageCash/transaction_form.html', {'form': form, 'title': 'Add Cash'})


@login_required
def edit_cash_view(request, pk):
    entry = get_object_or_404(AddCash, pk=pk, user=request.user)
    form = AddCashForm(request.POST or None, instance=entry)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Cash entry updated.")
        return redirect('ManageCash:dashboard')
    return render(request, 'ManageCash/transaction_form.html', {'form': form, 'title': 'Edit Cash Entry'})


@login_required
def delete_cash_view(request, pk):
    entry = get_object_or_404(AddCash, pk=pk, user=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, "Cash entry deleted.")
        return redirect('ManageCash:dashboard')
    return render(request, 'ManageCash/confirm_delete.html', {'object': entry, 'type_label': 'cash entry'})


@login_required
def add_expense_view(request):
    form = ExpenseForm(request.POST or None, initial={'datetime': timezone.now()})
    if request.method == 'POST' and form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        messages.success(request, "Expense added.")
        return redirect('ManageCash:dashboard')
    return render(request, 'ManageCash/transaction_form.html', {'form': form, 'title': 'Add Expense'})


@login_required
def edit_expense_view(request, pk):
    entry = get_object_or_404(Expense, pk=pk, user=request.user)
    form = ExpenseForm(request.POST or None, instance=entry)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Expense updated.")
        return redirect('ManageCash:dashboard')
    return render(request, 'ManageCash/transaction_form.html', {'form': form, 'title': 'Edit Expense'})


@login_required
def delete_expense_view(request, pk):
    entry = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, "Expense deleted.")
        return redirect('ManageCash:dashboard')
    return render(request, 'ManageCash/confirm_delete.html', {'object': entry, 'type_label': 'expense'})
