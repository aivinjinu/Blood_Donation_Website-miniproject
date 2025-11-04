from django.core.management.base import BaseCommand
from core.models import State, District # Make sure to import your models

class Command(BaseCommand):
    help = 'Populates the database with states and districts'

    def handle(self, *args, **kwargs):
        # --- Clear existing data to avoid duplicates ---
        self.stdout.write(self.style.WARNING('Clearing old location data...'))
        District.objects.all().delete()
        State.objects.all().delete()

        self.stdout.write(self.style.SUCCESS('Old data cleared.'))
        self.stdout.write('Populating new location data...')

        # --- Kerala ---
        kerala = State.objects.create(name='Kerala')
        districts_kerala = [
            'Thiruvananthapuram', 'Kollam', 'Pathanamthitta', 'Alappuzha',
            'Kottayam', 'Idukki', 'Ernakulam', 'Thrissur', 'Palakkad',
            'Malappuram', 'Kozhikode', 'Wayanad', 'Kannur', 'Kasaragod'
        ]
        for district in districts_kerala:
            District.objects.create(name=district, state=kerala)

        # --- Karnataka ---
        karnataka = State.objects.create(name='Karnataka')
        districts_karnataka = [
            'Bangalore Urban', 'Bangalore Rural', 'Mysore', 'Mandya', 
            'Udupi', 'Mangalore (Dakshina Kannada)', 'Belgaum', 'Kolar'
        ]
        for district in districts_karnataka:
            District.objects.create(name=district, state=karnataka)

        # --- Tamil Nadu ---
        tamil_nadu = State.objects.create(name='Tamil Nadu')
        districts_tamil_nadu = [
            'Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli', 
            'Salem', 'Vellore', 'Kanyakumari'
        ]
        for district in districts_tamil_nadu:
            District.objects.create(name=district, state=tamil_nadu)

        self.stdout.write(self.style.SUCCESS(
            f'Successfully populated {State.objects.count()} states and {District.objects.count()} districts.'
        ))
