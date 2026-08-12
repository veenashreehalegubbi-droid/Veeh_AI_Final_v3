from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    phone=models.CharField(max_length=20,blank=True)
    aadhaar_last4=models.CharField(max_length=4,blank=True)
    pan_masked=models.CharField(max_length=20,blank=True)
    address=models.TextField(blank=True)
    dl_number=models.CharField(max_length=40,blank=True)
    vehicle_number=models.CharField(max_length=30,blank=True)
    avatar=models.ImageField(upload_to="avatars/",blank=True,null=True)
    otp_verified=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    def completion(self):
        fields=[self.phone,self.address,self.dl_number,self.vehicle_number,self.pan_masked]
        return int(sum(bool(x) for x in fields)*20)

class Vehicle(models.Model):
    FUEL_CHOICES=[("Petrol","Petrol"),("Diesel","Diesel"),("EV","EV"),("Hybrid","Hybrid")]
    name=models.CharField(max_length=120)
    brand=models.CharField(max_length=80)
    launch_date=models.DateField()
    price_from=models.DecimalField(max_digits=12,decimal_places=2)
    fuel=models.CharField(max_length=20,choices=FUEL_CHOICES,default="Petrol")
    image=models.ImageField(upload_to="vehicles/",blank=True,null=True)
    description=models.TextField(blank=True)
    is_new=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    title=models.CharField(max_length=180)
    message=models.TextField()
    vehicle=models.ForeignKey(Vehicle,on_delete=models.CASCADE,blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    active=models.BooleanField(default=True)

class Prediction(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    brand=models.CharField(max_length=80)
    model_name=models.CharField(max_length=100)
    year=models.PositiveIntegerField()
    km_driven=models.PositiveIntegerField()
    fuel=models.CharField(max_length=30)
    transmission=models.CharField(max_length=30)
    predicted_price=models.DecimalField(max_digits=12,decimal_places=2)
    created_at=models.DateTimeField(auto_now_add=True)

class VehicleLookup(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    vehicle_number=models.CharField(max_length=30)
    result=models.JSONField(default=dict)
    source_label=models.CharField(max_length=120,default="Demo data")
    created_at=models.DateTimeField(auto_now_add=True)

class Fine(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    vehicle_number=models.CharField(max_length=30)
    offence=models.CharField(max_length=180)
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    status=models.CharField(max_length=30,default="Unpaid")
    issued_on=models.DateField(auto_now_add=True)

class Subscription(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    plan=models.CharField(max_length=40,default="None")
    amount=models.DecimalField(max_digits=8,decimal_places=2,default=0)
    active=models.BooleanField(default=False)
    started_at=models.DateTimeField(blank=True,null=True)
