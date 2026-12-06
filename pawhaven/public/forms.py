from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()

from django import forms

from .models import AdoptionApplication, ContactMessage, RescueReport


class RescueReportForm(forms.ModelForm):
    urgency = forms.ChoiceField(
        choices=RescueReport.Urgency.choices,
        widget=forms.RadioSelect,
        initial=RescueReport.Urgency.LOW,
    )

    class Meta:
        model = RescueReport
        fields = ["location", "image", "urgency", "description"]
        widgets = {
            "location": forms.TextInput(attrs={"placeholder": "Enter Location"}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "description": forms.Textarea(
                attrs={"placeholder": "Description...", "rows": 4}
            ),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}


class AdoptionApplicationForm(forms.ModelForm):
    class Meta:
        model = AdoptionApplication
        fields = ["applicant_name", "email", "phone", "home_experience"]
        widgets = {"home_experience": forms.Textarea(attrs={"rows": 5})}

    
    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        already_applied = AdoptionApplication.objects.filter(
            email__iexact=email,
            status__in=[
                AdoptionApplication.Status.PENDING,
                AdoptionApplication.Status.APPROVED,
            ],
        ).exists()
        if already_applied:
            raise forms.ValidationError(
                "This email already has an adoption application. "
                "Only 1 application per email is allowed.",
                code="duplicate_email",
            )
        return email

class SignUpForm(UserCreationForm):
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email