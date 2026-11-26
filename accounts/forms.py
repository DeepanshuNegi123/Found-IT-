from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class UserRegistrationForm(UserCreationForm):
    phone = forms.CharField(max_length=20, required=False, help_text="Contact number for SMS/call alerts")
    campus_id = forms.CharField(max_length=50, required=True, help_text="Student ID or Campus Staff Badge ID")

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'campus_id', 'phone', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Give Bootstrap/Tailwind standard styling to inputs
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none text-slate-800'
            })
