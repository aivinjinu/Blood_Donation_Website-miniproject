import datetime
from django.db import models
from django.contrib.auth.models import User
from phonenumber_field.modelfields import PhoneNumberField
from django.core.validators import MinValueValidator

class BloodGroup(models.TextChoices):
    A_POSITIVE = 'A+', 'A+'
    A_NEGATIVE = 'A-', 'A-'
    B_POSITIVE = 'B+', 'B+'
    B_NEGATIVE = 'B-', 'B-'
    AB_POSITIVE = 'AB+', 'AB+'
    AB_NEGATIVE = 'AB-', 'AB-'
    O_POSITIVE = 'O+', 'O+'
    O_NEGATIVE = 'O-', 'O-'

class State(models.Model):
    name = models.CharField(max_length=100)
   
    def __str__(self):
        return self.name

class District(models.Model):
    name = models.CharField(max_length=100)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='districts')
   
    def __str__(self):
        return f"{self.name}, {self.state.name}"

class Donor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='donor_profile')
    phone_number = PhoneNumberField(unique=True)
    date_of_birth = models.DateField(null=True, blank=True)
    # age = models.IntegerField()  <-- This is now removed
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
    address = models.TextField()
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True)
    state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True)
    pincode = models.CharField(max_length=6)
    last_donation_date = models.DateField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
   
    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = datetime.date.today()
        # This calculates age correctly
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
   
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.blood_group}"

class Organization(models.Model):
    ORG_TYPE_CHOICES = [
        ('NCC', 'NCC'),
        ('NSS', 'NSS'),
        ('YMCA', 'YMCA'),
        ('OTHER', 'Other'),
    ]
   
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='organization')
    name = models.CharField(max_length=200)
    organization_type = models.CharField(max_length=50, choices=ORG_TYPE_CHOICES, default='OTHER')
    address = models.TextField()
    head_name = models.CharField(max_length=200)
    phone_number = PhoneNumberField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
   
    def __str__(self):
        return self.name

class BloodBank(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True)
    state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True)
    phone_number = PhoneNumberField()
    email = models.EmailField(blank=True)
    available_blood_groups = models.JSONField(default=dict)  # The temporary workaround uses this
    is_active = models.BooleanField(default=True)
   
    def __str__(self):
        return self.name

# This is the *recommended* model to replace the JSONField in BloodBank
class BloodInventory(models.Model):
    blood_bank = models.ForeignKey(BloodBank, on_delete=models.CASCADE, related_name='inventory')
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
    units = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )

    class Meta:
        unique_together = ('blood_bank', 'blood_group') 
        ordering = ['blood_bank', 'blood_group']

    def __str__(self):
        return f"{self.blood_bank.name} - {self.blood_group}: {self.units} units"

class DonationHistory(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donations')
    donation_date = models.DateField()
    location = models.CharField(max_length=200, blank=True)
    blood_bank = models.ForeignKey(BloodBank, on_delete=models.SET_NULL, null=True, blank=True)
    units = models.DecimalField(max_digits=4, decimal_places=2, default=1)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
   
    class Meta:
        ordering = ['-donation_date']
   
    def __str__(self):
        return f"{self.donor.user.get_full_name()} - {self.donation_date}"

class BloodRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('FULFILLED', 'Fulfilled'),
        ('CANCELLED', 'Cancelled'),
    ]
   
    requester_name = models.CharField(max_length=200)
    requester_phone = PhoneNumberField()
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True)
    state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True)
    units_needed = models.IntegerField(default=1)
    urgency = models.CharField(max_length=50, choices=[
        ('URGENT', 'Urgent'),
        ('NORMAL', 'Normal'),
    ], default='NORMAL')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
   
    class Meta:
        ordering = ['-created_at']
   
    def __str__(self):
        return f"{self.requester_name} - {self.blood_group}"