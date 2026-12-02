from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from items.models import Item
from .models import Claim, HandoverRecord
from .forms import ClaimSubmissionForm, HandoverOTPForm


def is_security(user):
    return user.is_authenticated and user.is_security_officer


@login_required
def submit_claim_view(request, item_id):
    """
    Submits an ownership verification claim against a found item.
    Presents the reporter's challenge question to the claimant.
    """
    item = get_object_or_404(Item, id=item_id, item_type='found')

    # Guard: prevent reporter from claiming their own item
    if item.reported_by == request.user:
        messages.error(request, "You cannot claim an item that you reported finding.")
        return redirect('item_detail', item_id=item.id)

    # Check for existing active claim by this user
    existing_claim = Claim.objects.filter(item=item, claimant=request.user, status__in=['PENDING', 'APPROVED']).first()
    if existing_claim:
        messages.warning(request, "You already have an active claim under evaluation for this item.")
        return redirect('my_activity')

    challenge_question = item.private_detail.secret_question if hasattr(item, 'private_detail') else "Please describe any identifying traits."

    if request.method == 'POST':
        form = ClaimSubmissionForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                claim = form.save(commit=False)
                claim.item = item
                claim.claimant = request.user
                claim.save()

                item.status = 'CLAIM_PENDING'
                item.save()

            messages.success(request, "Your claim and verification answers were submitted to Campus Security!")
            return redirect('my_activity')
    else:
        form = ClaimSubmissionForm()

    return render(request, 'custody/claim_form.html', {
        'item': item,
        'form': form,
        'challenge_question': challenge_question,
    })


@user_passes_test(is_security, login_url='login')
def security_queue_view(request):
    """
    Campus Security Console:
    Review ownership verification claims and conduct OTP-supervised handovers.
    """
    pending_claims = Claim.objects.filter(status='PENDING').select_related('item', 'claimant', 'item__private_detail')
    approved_claims = Claim.objects.filter(status='APPROVED').select_related('item', 'claimant', 'handover')
    completed_handovers = HandoverRecord.objects.filter(is_verified=True).select_related('claim', 'claim__item', 'verified_by').order_by('-handed_over_at')[:10]

    return render(request, 'custody/security_queue.html', {
        'pending_claims': pending_claims,
        'approved_claims': approved_claims,
        'completed_handovers': completed_handovers,
    })


@user_passes_test(is_security, login_url='login')
def review_claim_view(request, claim_id):
    """
    Allows Security Officer to evaluate claimant's answer against the reporter's private details.
    """
    claim = get_object_or_404(Claim.objects.select_related('item', 'item__private_detail', 'claimant'), id=claim_id)

    if request.method == 'POST':
        action = request.POST.get('action')
        reviewer_notes = request.POST.get('reviewer_notes', '').strip()

        with transaction.atomic():
            claim.reviewed_by = request.user
            claim.reviewer_notes = reviewer_notes

            if action == 'approve':
                claim.status = 'APPROVED'
                claim.save()

                # Generate HandoverRecord with 6-digit OTP
                HandoverRecord.objects.get_or_create(claim=claim)

                claim.item.status = 'HANDOVER_READY'
                claim.item.save()
                messages.success(request, f"Claim #{claim.id} approved! 6-digit pickup OTP generated for claimant.")

            elif action == 'reject':
                claim.status = 'REJECTED'
                claim.save()

                # Check if other pending claims remain; if none, revert item status
                has_other_claims = Claim.objects.filter(item=claim.item, status__in=['PENDING', 'APPROVED']).exists()
                if not has_other_claims:
                    claim.item.status = 'REPORTED'
                    claim.item.save()

                messages.info(request, f"Claim #{claim.id} rejected due to mismatched verification.")

        return redirect('security_queue')

    return render(request, 'custody/review_claim.html', {
        'claim': claim,
    })


@user_passes_test(is_security, login_url='login')
def verify_handover_otp_view(request, handover_id):
    """
    Supervised Handover:
    Security Officer validates claimant's 6-digit OTP during physical in-person desk release.
    """
    handover = get_object_or_404(HandoverRecord.objects.select_related('claim', 'claim__item', 'claim__claimant'), id=handover_id)

    if request.method == 'POST':
        form = HandoverOTPForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp_code'].strip()

            if entered_otp == handover.otp_code:
                with transaction.atomic():
                    handover.is_verified = True
                    handover.verified_by = request.user
                    handover.handed_over_at = timezone.now()
                    handover.custody_location = form.cleaned_data.get('custody_location') or handover.custody_location
                    handover.handover_notes = form.cleaned_data.get('handover_notes', '')
                    handover.save()

                    # Transition statuses
                    handover.claim.status = 'COMPLETED'
                    handover.claim.save()

                    handover.claim.item.status = 'RESOLVED'
                    handover.claim.item.save()

                messages.success(request, f"OTP Verified! Item '{handover.claim.item.title}' officially returned to {handover.claim.claimant.username}.")
                return redirect('security_queue')
            else:
                messages.error(request, "Incorrect OTP! Please ask the claimant to check their FoundIt dashboard.")
    else:
        form = HandoverOTPForm(initial={'custody_location': handover.custody_location})

    return render(request, 'custody/verify_handover.html', {
        'handover': handover,
        'form': form,
    })


@login_required
def submit_handover_feedback_view(request, handover_id):
    """
    Allows the verified owner (claimant) to rate their handover experience (1-5 stars)
    and leave optional feedback once the item has been returned.
    """
    handover = get_object_or_404(
        HandoverRecord.objects.select_related('claim', 'claim__item', 'claim__claimant'),
        id=handover_id,
        claim__claimant=request.user,
        claim__status='COMPLETED',
    )

    if request.method == 'POST':
        raw_rating = request.POST.get('rating', '').strip()
        comment = request.POST.get('feedback_comment', '').strip()

        if raw_rating in {'1', '2', '3', '4', '5'}:
            handover.feedback_rating = int(raw_rating)
            handover.feedback_comment = comment
            handover.feedback_submitted_at = timezone.now()
            handover.save()
            messages.success(request, f"Thank you for rating your recovery of '{handover.claim.item.title}'!")
        else:
            messages.error(request, "Please select a star rating between 1 and 5.")

    return redirect('my_activity')
