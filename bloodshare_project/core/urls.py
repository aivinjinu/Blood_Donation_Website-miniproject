from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('find-blood/', views.find_blood, name='find_blood'),
    path('search-results/', views.search_results, name='search_results'),
    path('blood-banks/', views.blood_banks_list, name='blood_banks'),
   
    # Registration (OTP paths are removed)
    path('register/donor/', views.register_donor, name='register_donor'),
    path('register/organization/', views.register_organization, name='register_organization'),
   
    # Profile
    path('profile/', views.donor_profile, name='donor_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # This is the new path for logging a donation:
    path('profile/add-donation/', views.add_donation, name='add_donation'),
   
    # Auth
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
   
    # AJAX
    path('api/get-districts/', views.get_districts, name='get_districts'),
]

