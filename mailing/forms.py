from django import forms
from .models import Mail

class ComposeForm(forms.ModelForm):
    recipient_email = forms.EmailField(label="To")  # free email input

    class Meta:
        model = Mail
        fields = ['recipient_email', 'subject', 'body']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Subject'}),
            'body': forms.Textarea(attrs={'placeholder': 'Write your message here...'}),
        }
