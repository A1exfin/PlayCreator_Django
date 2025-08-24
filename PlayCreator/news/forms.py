from django import forms
from .models import NewsPost


class NewsCreationForm(forms.ModelForm):
    class Meta:
        model = NewsPost
        fields = ('title', 'photo', 'content', 'is_published')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control-file', }),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
