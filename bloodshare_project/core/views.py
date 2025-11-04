from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from datetime import datetime, timedelta
from .models import *
from .forms import *
import random
from django.utils import timezone
from collections import defaultdict

def home(request):
    """Welcome/Home page"""
    return render(request, 'home.html')

def about(request):
    """About Us page"""
    return render(request, 'about.html')

def register_donor(request):
    """Donor registration (Refactored)"""
    if request.method == 'POST':
        form = DonorRegistrationForm(request.POST)
        if form.is_valid():
            # The form's save() method now creates both User and Donor
            user = form.save() 
           
            # Log the user in
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to BloodShare.')
            return redirect('donor_profile')
        else:
            # Form is invalid, it will re-render with errors
            pass
    else:
        form = DonorRegistrationForm()
   
    return render(request, 'register_donor.html', {'form': form})

def register_organization(request):
    """Organization registration"""
    if request.method == 'POST':
        form = OrganizationRegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1']
            )
           
            org = form.save(commit=False)
            org.user = user
            org.save()
           
            messages.success(request, 'Organization registered successfully!')
            return redirect('login')
    else:
        form = OrganizationRegistrationForm()
   
    return render(request, 'register_organization.html', {'form': form})

@login_required
def donor_profile(request):
    """Donor profile view"""
    try:
        donor = request.user.donor_profile
        donations = DonationHistory.objects.filter(donor=donor)[:5]
        context = {
            'donor': donor,
            'donations': donations,
        }
        return render(request, 'donor_profile.html', context)
    except Donor.DoesNotExist:
        messages.error(request, 'Donor profile not found. Are you registered as an organization?')
        return redirect('home')

@login_required
def edit_profile(request):
    """Edit donor profile"""
    try:
        donor = request.user.donor_profile
    except Donor.DoesNotExist:
        messages.error(request, 'Donor profile not found')
        return redirect('home')
   
    if request.method == 'POST':
        form = DonorProfileEditForm(request.POST, instance=donor)
        
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        
        if form.is_valid():
            user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('donor_profile')
    else:
        form = DonorProfileEditForm(instance=donor, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
   
    return render(request, 'edit_profile.html', {'form': form, 'user': request.user})


def find_blood(request):
    """
    Step 1: Find blood - MODIFIED to ask for location.
    """
    if request.method == 'POST':
        form = BloodRequestForm(request.POST)
        if form.is_valid():
            blood_group = form.cleaned_data['blood_group']
            state = form.cleaned_data.get('state')
            district = form.cleaned_data.get('district')
            
            # Store IDs in session
            request.session['search_params'] = {
                'blood_group': blood_group,
                'state_id': state.id if state else None,
                'district_id': district.id if district else None,
            }
           
            return redirect('search_results')
    else:
        form = BloodRequestForm()
   
    states = State.objects.all()
   
    return render(request, 'recipient_details.html', {
        'form': form,
        'states': states
    })
# In core/views.py

def search_results(request):
    """
    Step 2: Display blood donors (REWORKED)
    We no longer group in the view. We just get a sorted list.
    """
    search_params = request.session.get('search_params')
    if not search_params:
        return redirect('find_blood')
   
    blood_group = search_params.get('blood_group')
    state_id = search_params.get('state_id')
    district_id = search_params.get('district_id')
   
    # 1. Start with the base query
    donors = Donor.objects.filter(
        blood_group=blood_group,
        is_verified=True,
        is_available=True
    )
    
    # 2. Apply location filters if they exist
    if state_id:
        donors = donors.filter(state_id=state_id)
    if district_id:
        donors = donors.filter(district_id=district_id)
   
    # 3. THIS IS THE KEY CHANGE:
    #    Instead of complex grouping, just sort the results.
    #    The template will handle printing the state names.
    donors_list = donors.select_related('user', 'state', 'district').order_by('state__name', 'district__name')
   
    context = {
        'donors': donors_list, # Pass the flat, sorted list
        'blood_group': blood_group,
        'has_donor_results': donors_list.exists(), # Check if the list has anything
    }
   
    return render(request, 'blood_donors.html', context)


# --- REPLACE THE 'blood_banks_list' FUNCTION WITH THIS ---

def blood_banks_list(request):
    """
    Step 2 (Alternate): Display blood banks (REWORKED)
    We apply the same simpler logic here.
    """
    search_params = request.session.get('search_params', {})
    blood_group = search_params.get('blood_group')
    state_id = search_params.get('state_id')
    district_id = search_params.get('district_id')

    # 1. Filter by location in the DB and SORT
    all_banks = BloodBank.objects.filter(is_active=True)
    
    if state_id:
        all_banks = all_banks.filter(state_id=state_id)
    if district_id:
        all_banks = all_banks.filter(district_id=district_id)
    
    # Sort by state name
    all_banks = all_banks.select_related('district', 'state').order_by('state__name', 'district__name')

    # 2. Filter by blood group in Python (JSON workaround)
    filtered_banks = []
    if blood_group:
        for bank in all_banks:
            if bank.available_blood_groups.get(blood_group, 0) > 0:
                filtered_banks.append(bank)
    else:
        filtered_banks = list(all_banks) # Use the sorted list

    context = {
        'banks': filtered_banks, # Pass the flat, sorted list
        'blood_group': blood_group,
        'has_bank_results': bool(filtered_banks),
    }
    return render(request, 'blood_banks.html', context)

# AJAX endpoint
def get_districts(request):
    """Get districts by state (AJAX)"""
    state_id = request.GET.get('state_id')
    if not state_id:
        return JsonResponse([], safe=False)
        
    districts = District.objects.filter(state_id=state_id).values('id', 'name')
    return JsonResponse(list(districts), safe=False)

def user_login(request):
    """Login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'login.html')

        user = authenticate(request, username=username, password=password)
       
        if user is not None:
            login(request, user)
            try:
                if user.donor_profile:
                    return redirect('donor_profile')
            except Donor.DoesNotExist:
                if hasattr(user, 'organization'):
                     messages.success(request, f"Welcome, {user.organization.name}!")
                     return redirect('home')
                if user.is_superuser:
                    messages.success(request, f"Welcome, admin!")
                    return redirect('/admin/')
            
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials. Please try again.')
   
    return render(request, 'login.html')

def user_logout(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('home')

@login_required
def add_donation(request):
    """Add a new donation record"""
    try:
        donor = request.user.donor_profile
    except Donor.DoesNotExist:
        messages.error(request, 'You must be a donor to log a donation.')
        return redirect('home')

    if request.method == 'POST':
        form = DonationHistoryForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = donor
            donation.save()
            
            if not donor.last_donation_date or donation.donation_date > donor.last_donation_date:
                donor.last_donation_date = donation.donation_date
                donor.save()
                
            messages.success(request, 'Donation record added successfully!')
            return redirect('donor_profile')
    else:
        form = DonationHistoryForm()
        
    return render(request, 'add_donation.html', {'form': form})