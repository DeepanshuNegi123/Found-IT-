from django import forms
from .models import Item, PrivateDetail


class ItemReportForm(forms.ModelForm):
    date_lost_or_found = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        help_text="Date incident occurred"
    )

    class Meta:
        model = Item
        fields = [
            'item_type',
            'title',
            'category',
            'location',
            'location_detail',
            'date_lost_or_found',
            'description',
            'photo'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Public description visible to all students. Do not share secret identifying marks.'}),
            'location_detail': forms.TextInput(attrs={'placeholder': 'e.g., Table 4, 2nd floor silent reading room'}),
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Blue Dell Inspiron 15'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none text-slate-800')


class PrivateDetailForm(forms.ModelForm):
    secret_question = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., What wallpaper image is on the lockscreen?'})
    )
    secret_answer = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Spiderman comic poster / Pink flowers'})
    )

    class Meta:
        model = PrivateDetail
        fields = ['secret_question', 'secret_answer', 'security_notes']
        widgets = {
            'security_notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Confidential notes for campus security custody desk only.'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'w-full px-4 py-2 border border-amber-300 bg-amber-50/30 rounded-lg focus:ring-2 focus:ring-amber-500 focus:outline-none text-slate-800')
