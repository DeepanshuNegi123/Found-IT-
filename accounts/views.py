from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm
from items.models import Item
from custody.models import Claim


def register_view(request):
    if request.user.is_authenticated:
        return redirect('board')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to FoundIt, {user.username}!")
            return redirect('board')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('board')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Signed in as {user.username} ({user.get_role_display()})")
            return redirect(request.GET.get('next', 'board'))
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect('board')


@login_required
def my_activity_view(request):
    """Dashboard showing user's own lost/found reports and claim statuses with active OTPs."""
    user = request.user
    my_reports = (
        Item.objects.filter(reported_by=user)
        .select_related('category', 'location')
        .prefetch_related('claims__claimant', 'claims__handover')
        .order_by('-created_at')
    )
    my_claims = (
        Claim.objects.filter(claimant=user)
        .select_related('item', 'item__category', 'item__location', 'item__reported_by', 'handover')
        .order_by('-created_at')
    )

    return render(request, 'accounts/activity.html', {
        'my_reports': my_reports,
        'my_claims': my_claims,
    })
