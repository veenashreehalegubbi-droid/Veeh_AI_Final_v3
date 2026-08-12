from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from datetime import date
from core.models import Profile, Vehicle, Fine

class Command(BaseCommand):
    help="Seed Veeh AI demo data and 2026 India new-car catalogue"
    def handle(self,*args,**kwargs):
        u,_=User.objects.get_or_create(username="demo",defaults={"email":"demo@example.com"})
        u.set_password("Demo@12345"); u.save()
        Profile.objects.get_or_create(user=u,defaults={"phone":"9000000000","vehicle_number":"KA01AB1234","dl_number":"KA-DEMO-1234","otp_verified":True})
        cars=[
          ("Toyota","Urban Cruiser Ebella",date(2026,1,20),2360000,"EV","Launched in India Jan 20, 2026."),
          ("Renault","Duster 2026",date(2026,3,15),1049000,"Petrol","Launched in India in March 2026."),
          ("Honda","City 2026",date(2026,5,15),1200000,"Petrol","2026 update launched in May 2026."),
          ("Tata","Tiago 2026",date(2026,5,20),469000,"Petrol","2026 Tiago update launched in May 2026."),
          ("Tata","Tiago EV 2026",date(2026,5,20),699000,"EV","2026 Tiago EV update launched in May 2026."),
          ("MG","Majestor",date(2026,5,15),4099000,"Diesel","Launched in India in May 2026."),
          ("Skoda","Kodiaq RS",date(2026,6,22),6699000,"Petrol","Bookings opened June 22; launched/introduced in 2026."),
          ("Renault","Kwid 2026",date(2026,7,3),452900,"Petrol","2026 Kwid update; Renault India shows 2026 offers."),
          ("Honda","Elevate EV",date(2026,8,15),1800000,"EV","Expected Aug 15, 2026 — announced/expected, not yet launched as of Aug 11."),
          ("Mahindra","Thar E",date(2026,8,15),2500000,"EV","Expected Aug 15, 2026 — announced/expected, not yet launched as of Aug 11."),
          ("Mahindra","Scorpio N Facelift",date(2026,8,15),1350000,"Diesel","Expected Aug 15, 2026 — verify official launch status."),
          ("Mahindra","Global Pik Up",date(2026,8,16),2500000,"Diesel","Expected Aug 16, 2026 — verify official launch status."),
          ("Skoda","Slavia Facelift",date(2026,8,18),1099000,"Petrol","Expected Aug 18, 2026 — upcoming as of Aug 11."),
        ]
        for brand,name,launch,price,fuel,desc in cars:
            Vehicle.objects.update_or_create(name=name,defaults={"brand":brand,"launch_date":launch,"price_from":Decimal(price),"fuel":fuel,"description":desc})
        if not Fine.objects.filter(user=u).exists():
            Fine.objects.create(user=u,vehicle_number="KA01AB1234",offence="Demo: seat-belt violation",amount=Decimal("500"))
            Fine.objects.create(user=u,vehicle_number="KA01AB1234",offence="Demo: parking violation",amount=Decimal("1000"))
        self.stdout.write(self.style.SUCCESS("Veeh AI demo account and 2026 car catalogue seeded."))
