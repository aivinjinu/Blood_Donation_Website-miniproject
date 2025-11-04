from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Donor, Organization, BloodBank, DonationHistory, BloodRequest, BloodGroup, District, State
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from django.db import transaction
from datetime import datetime

class DonorRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True)
    
    date_of_birth = forms.DateField(
        label='Date of Birth',
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True
    )
    
    blood_group = forms.ChoiceField(choices=[('', 'Select Blood Group')] + list(BloodGroup.choices))
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}))
    district = forms.ModelChoiceField(queryset=District.objects.all())
    state = forms.ModelChoiceField(queryset=State.objects.all())
    pincode = forms.CharField(max_length=6)
    last_donation_month = forms.ChoiceField(
        choices=[('', 'Month')] + [(str(i), str(i)) for i in range(1, 13)],
        required=False
    )
    last_donation_year = forms.ChoiceField(
        choices=[('', 'Year')] + [(str(i), str(i)) for i in range(2020, 2026)],
        required=False
    )
   
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set all fields as required for simplicity, except donation date
        for field_name, field in self.fields.items():
            if field_name not in ['last_donation_month', 'last_donation_year']:
                field.required = True
        
        self.fields['password1'].required = True
        self.fields['password2'].required = True

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exclude(username=self.instance.username).exists():
            raise forms.ValidationError("A user with this email address already exists.")
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if Donor.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError("A donor with this phone number already exists.")
        return phone_number

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        
        if commit:
            user.save()

        donor = Donor.objects.create(
            user=user,
            phone_number=self.cleaned_data['phone_number'],
            date_of_birth=self.cleaned_data['date_of_birth'], # Use date_of_birth
            blood_group=self.cleaned_data['blood_group'],
            address=self.cleaned_data['address'],
            district=self.cleaned_data['district'],
            state=self.cleaned_data['state'],
            pincode=self.cleaned_data['pincode'],
            is_verified=True
        )
        
        month = self.cleaned_data.get('last_donation_month')
        year = self.cleaned_data.get('last_donation_year')
        if month and year:
            try:
                donor.last_donation_date = datetime(int(year), int(month), 1).date()
                if commit:
                    donor.save()
            except ValueError:
                pass
        
        return user

class OrganizationRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput, label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')
   
    class Meta:
        model = Organization
        fields = ['name', 'organization_type', 'address', 'head_name', 'phone_number']
   
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2

class DonorProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    email = forms.EmailField()
   
    class Meta:
        model = Donor
        fields = ['phone_number', 'date_of_birth', 'blood_group', 'address',
                  'district', 'state', 'pincode', 'last_donation_date']
        widgets = {
            'last_donation_date': forms.DateInput(attrs={'type': 'date'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

class BloodRequestForm(forms.ModelForm):
    state = forms.ModelChoiceField(
        queryset=State.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_state'})
    )
    district = forms.ModelChoiceField(
        queryset=District.objects.none(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_district'})
    )

    class Meta:
        model = BloodRequest
        fields = ['blood_group', 'state', 'district']
        widgets = {
            'blood_group': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['district'].queryset = District.objects.none()

        if 'state' in self.data:
            try:
                state_id = int(self.data.get('state'))
                self.fields['district'].queryset = District.objects.filter(state_id=state_id).order_by('name')
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.state:
            self.fields['district'].queryset = self.instance.state.districts.order_by('name')

class DonationHistoryForm(forms.ModelForm):
    class Meta:
        model = DonationHistory
        fields = ['donation_date', 'location', 'blood_bank', 'units', 'notes']
        widgets = {
            'donation_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }