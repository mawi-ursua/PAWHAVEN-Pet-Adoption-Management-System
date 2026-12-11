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
    REQUIRED_EXTRA = [
        "address", "age", "civil_status", "occupation",
        "home_type", "living_space",
        "has_allergies", "hours_alone",
        "owned_pet_before",
        "monthly_budget", "emergency_costs",
    ]

    class Meta:
        model = AdoptionApplication
        fields = [
            "applicant_name", "phone", "email", "address", "age",
            "civil_status", "occupation",
            "home_type", "living_space",
            "has_allergies", "hours_alone",
            "owned_pet_before", "previous_pets_outcome", "pets_vaccinated",
            "monthly_budget", "emergency_costs",
        ]
        labels = {
            "applicant_name": "Full Name",
            "phone": "Contact Number",
            "email": "Email Address",
            "address": "Address",
            "age": "Age",
            "civil_status": "Civil Status",
            "occupation": "Occupation",
            "home_type": "What type of home do you live in?",
            "living_space": "Do you own or rent your living space?",
            "has_allergies": "Are there any members with allergies to animals?",
            "hours_alone": "How many hours in a day will the pet be left alone?",
            "owned_pet_before": "Have you ever owned a pet before?",
            "previous_pets_outcome": "What happened to your previous pets?",
            "pets_vaccinated": "Are your current pets vaccinated & neutered?",
            "monthly_budget": "What is your estimated monthly budget for your pet? (PHP)",
            "emergency_costs": "Are you prepared to cover emergency veterinary care costs?",
        }
        widgets = {
            "previous_pets_outcome": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in self.REQUIRED_EXTRA:
            self.fields[name].required = True
        self.fields["phone"].required = True

    def clean_age(self):
        age = self.cleaned_data["age"]
        if age is not None and age < 18:
            raise forms.ValidationError("Applicants must be at least 18 years old.")
        return age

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

    def save(self, commit=True):
        app = super().save(commit=False)
        app.home_experience = (
            f"{app.get_home_type_display()}, {app.get_living_space_display().lower()}. "
            f"Owned a pet before: {app.get_owned_pet_before_display()}. "
            f"Hours alone per day: {app.hours_alone}. "
            f"Monthly budget: PHP {app.monthly_budget}."
        )
        if commit:
            app.save()
        return app



    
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