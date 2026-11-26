from django import forms
from .models import Claim, HandoverRecord


class ClaimSubmissionForm(forms.ModelForm):
    class Meta:
        model = Claim
        fields = ['submitted_answer', 'additional_proof']
        widgets = {
            'submitted_answer': forms.TextInput(attrs={
                'placeholder': 'Your exact answer to the challenge question...',
                'class': 'w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none text-slate-800'
            }),
            'additional_proof': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Additional proofs (e.g. partial serial number, purchase date, distinct scratches, contents)...',
                'class': 'w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none text-slate-800'
            }),
        }


class HandoverOTPForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'placeholder': '6-digit OTP (e.g. 123456)',
            'class': 'w-full px-4 py-3 text-center text-2xl font-mono tracking-widest border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:outline-none'
        })
    )
    custody_location = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Locker number / Custody desk reference',
            'class': 'w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-slate-500 focus:outline-none'
        })
    )
    handover_notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 2,
            'placeholder': 'Physical ID verified (e.g. Student Card #21BCE102 checked)',
            'class': 'w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-slate-500 focus:outline-none'
        }),
        required=False
    )
