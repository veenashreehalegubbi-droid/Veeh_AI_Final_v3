from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class SignupForm(UserCreationForm):
    email=forms.EmailField(required=True)
    class Meta:
        model=User
        fields=("username","email","password1","password2")

class ProfileForm(forms.ModelForm):
    class Meta:
        model=Profile
        fields=("phone","aadhaar_last4","pan_masked","address","dl_number","vehicle_number","avatar")

class PredictForm(forms.Form):
    brand=forms.CharField(max_length=80)
    model_name=forms.CharField(max_length=100)
    year=forms.IntegerField(min_value=1990,max_value=2035)
    km_driven=forms.IntegerField(min_value=0,max_value=1000000)
    fuel=forms.ChoiceField(choices=[("Petrol","Petrol"),("Diesel","Diesel"),("CNG","CNG"),("EV","EV"),("Hybrid","Hybrid")])
    transmission=forms.ChoiceField(choices=[("Manual","Manual"),("Automatic","Automatic")])
    owner_count=forms.IntegerField(min_value=1,max_value=5,initial=1)
    asking_price=forms.DecimalField(min_value=0,required=False)
