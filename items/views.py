from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from .models import Item, Category, CampusLocation, PrivateDetail
from .forms import ItemReportForm, PrivateDetailForm
from .matcher import find_match_suggestions


def board_view(request):
    """
    Public Redacted Board:
    Lists items with public information only (title, category, location, date, public description, photo).
    Private identifying details are structurally omitted.
    """
    items = Item.objects.public_board()

    # Search filter
    q = request.GET.get('q', '').strip()
    if q:
        items = items.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q) |
            Q(location_detail__icontains=q)
        )

    # Category filter
    category_id = request.GET.get('category')
    if category_id:
        items = items.filter(category_id=category_id)

    # Campus Location filter
    location_id = request.GET.get('location')
    if location_id:
        items = items.filter(location_id=location_id)

    # Item Type filter (lost vs found)
    item_type = request.GET.get('type')
    if item_type in ('lost', 'found'):
        items = items.filter(item_type=item_type)

    categories = Category.objects.all()
    locations = CampusLocation.objects.all()

    return render(request, 'items/board.html', {
        'items': items,
        'categories': categories,
        'locations': locations,
        'selected_q': q,
        'selected_category': category_id,
        'selected_location': location_id,
        'selected_type': item_type,
    })


def item_detail_view(request, item_id):
    """
    Public Item Detail View:
    Displays public details and challenge question prompt for found items.
    Private answers and security notes are never passed to the context.
    """
    item = get_object_or_404(Item, id=item_id)

    # Retrieve question prompt only if available; answers are NEVER included
    challenge_question = None
    if hasattr(item, 'private_detail'):
        challenge_question = item.private_detail.secret_question

    return render(request, 'items/detail.html', {
        'item': item,
        'challenge_question': challenge_question,
    })


@login_required
def report_item_view(request):
    """
    Rapid mobile-first reporting view.
    If reporting a 'found' item, captures private identifying details for ownership challenge.
    Automatically initiates match suggestion lookup.
    """
    if request.method == 'POST':
        item_form = ItemReportForm(request.POST, request.FILES)
        private_form = PrivateDetailForm(request.POST)

        item_type = request.POST.get('item_type', 'found')
        is_found = (item_type == 'found')

        if is_found:
            if not request.POST.get('secret_question', '').strip():
                private_form.add_error('secret_question', 'Please provide a challenge question for found items.')
            if not request.POST.get('secret_answer', '').strip():
                private_form.add_error('secret_answer', 'Please provide the expected secret answer for found items.')

        # If found item, both forms are required; if lost item, only item_form is required
        forms_valid = item_form.is_valid() and (private_form.is_valid() if is_found else True)

        if forms_valid:
            with transaction.atomic():
                item = item_form.save(commit=False)
                item.reported_by = request.user
                item.save()

                if is_found:
                    private_detail = private_form.save(commit=False)
                    private_detail.item = item
                    private_detail.save()

            messages.success(request, f"'{item.title}' has been successfully reported!")

            # Check for immediate match suggestions
            matches = find_match_suggestions(item)
            if matches:
                messages.info(request, f"We found {len(matches)} potential match suggestion(s) on campus!")
                return redirect('item_matches', item_id=item.id)

            return redirect('board')
    else:
        # Prepopulate item_type from GET parameter if provided (?type=lost or ?type=found)
        initial_type = request.GET.get('type', 'found')
        item_form = ItemReportForm(initial={'item_type': initial_type})
        private_form = PrivateDetailForm()

    return render(request, 'items/report.html', {
        'item_form': item_form,
        'private_form': private_form,
    })


@login_required
def item_matches_view(request, item_id):
    """Shows automated multi-attribute matches for a given item report."""
    item = get_object_or_404(Item, id=item_id)
    matches = find_match_suggestions(item)

    return render(request, 'items/matches.html', {
        'item': item,
        'matches': matches,
    })
