from django.contrib import admin
from .models import Profile,Vehicle,Notification,Prediction,VehicleLookup,Fine,Subscription
admin.site.register([Profile,Vehicle,Notification,Prediction,VehicleLookup,Fine,Subscription])
