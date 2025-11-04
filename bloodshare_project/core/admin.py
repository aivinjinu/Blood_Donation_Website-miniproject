from django.contrib import admin
from .models import *

@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ['name', 'state']
    list_filter = ['state']
    search_fields = ['name', 'state__name']

@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ['user', 'blood_group', 'district', 'is_verified', 'is_available']
    list_filter = ['blood_group', 'is_verified', 'is_available', 'district']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization_type', 'is_verified']
    list_filter = ['organization_type', 'is_verified']
    search_fields = ['name']

@admin.register(BloodBank)
class BloodBankAdmin(admin.ModelAdmin):
    list_display = ['name', 'district', 'phone_number', 'is_active']
    list_filter = ['is_active', 'district']
    search_fields = ['name']

@admin.register(DonationHistory)
class DonationHistoryAdmin(admin.ModelAdmin):
    list_display = ['donor', 'donation_date', 'location', 'units']
    list_filter = ['donation_date']
    search_fields = ['donor__user__username']

# === OTPVerificationAdmin DELETED ===

@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ['requester_name', 'blood_group', 'district', 'urgency', 'status']
    list_filter = ['blood_group', 'urgency', 'status']
    search_fields = ['requester_name']

