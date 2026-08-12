import json, random, re
from decimal import Decimal
from urllib.parse import quote_plus
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET
from .forms import SignupForm, ProfileForm, PredictForm
from .models import Profile, Vehicle, Notification, Prediction, VehicleLookup, Fine, Subscription

OTP_TTL_SECONDS = 300

CAR_RESEARCH = {
    "2026 Renault Duster": "https://www.renault.co.in/",
    "2026 Honda City": "https://www.hondacarindia.com/",
    "2026 Tata Tiago": "https://cars.tatamotors.com/",
    "2026 Tata Tiago EV": "https://ev.tatamotors.com/",
    "Toyota Urban Cruiser Ebella": "https://www.toyotabharat.com/showroom/urbancruiser-ebella/index.html",
    "MG Majestor": "https://www.mgmotor.co.in/",
    "Skoda Kodiaq RS": "https://www.skoda-auto.co.in/models/kodiaq-rs/kodiaq-rs",
    "2026 Renault Kwid": "https://www.renault.co.in/cars/kwid.html",
    "Honda Elevate EV": "https://www.hondacarindia.com/",
    "Mahindra Thar E": "https://auto.mahindra.com/",
    "Mahindra Global Pik Up": "https://auto.mahindra.com/",
    "Skoda Slavia Facelift": "https://www.skoda-auto.co.in/",
    "Mahindra Scorpio N Facelift": "https://auto.mahindra.com/",
}

def home(request):
    return redirect("dashboard" if request.user.is_authenticated else "login")

def ensure_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile

def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            code = f"{random.randint(0, 999999):06d}"
            request.session["signup_user_id"] = user.id
            request.session["signup_otp"] = code
            request.session["signup_otp_created"] = timezone.now().timestamp()
            send_mail(
                "Veeh AI verification OTP",
                f"Hello {user.username},\n\nYour Veeh AI verification OTP is {code}.\nIt expires in 5 minutes.\n\nIf you did not create this account, ignore this email.",
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            messages.success(request, "OTP sent to your registered email address.")
            return redirect("verify_otp")
    else:
        form = SignupForm()
    return render(request, "auth/signup.html", {"form": form})

def verify_otp(request):
    if request.method == "POST":
        created = request.session.get("signup_otp_created", 0)
        expired = timezone.now().timestamp() - float(created) > OTP_TTL_SECONDS if created else True
        if expired:
            messages.error(request, "OTP expired. Please create the account again to receive a fresh OTP.")
        elif request.POST.get("otp") == request.session.get("signup_otp"):
            uid = request.session.get("signup_user_id")
            user = User.objects.get(id=uid)
            Profile.objects.update_or_create(user=user, defaults={"otp_verified": True})
            login(request, user)
            for k in ("signup_otp", "signup_user_id", "signup_otp_created"):
                request.session.pop(k, None)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid OTP.")
    return render(request, "auth/verify_otp.html")

@login_required
def dashboard(request):
    p = ensure_profile(request.user)
    vehicles = Vehicle.objects.order_by("-launch_date", "-created_at")[:6]
    notices = Notification.objects.filter(active=True).order_by("-created_at")[:5]
    fines = Fine.objects.filter(user=request.user, status="Unpaid")
    return render(request, "dashboard.html", {"profile": p, "vehicles": vehicles, "notices": notices, "fines": fines})

@login_required
def profile(request):
    p = ensure_profile(request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=p)
        if form.is_valid():
            form.save(); messages.success(request, "Profile updated.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=p)
    return render(request, "profile.html", {"form": form, "profile": p})

@login_required
def cars(request):
    vehicles = Vehicle.objects.order_by("-launch_date", "-created_at")
    return render(request, "cars.html", {"vehicles": vehicles, "car_sources": CAR_RESEARCH})

@login_required
def demo_launch(request):
    if request.method == "POST":
        v = Vehicle.objects.create(name="Veeh Nova X1", brand="Veeh Demo Motors", launch_date=timezone.localdate(), price_from=Decimal("849000"), fuel="Hybrid", description="Demo launch created from the Veeh AI dashboard.")
        Notification.objects.create(title="New car launched", message=f"{v.name} has just been added. Check out the car.", vehicle=v)
        messages.success(request, "🚗 New car launched — check out the car!", extra_tags="launch")
    return redirect("cars")

@login_required
@require_GET
def notification_feed(request):
    rows = Notification.objects.filter(active=True).order_by("-created_at")[:10]
    return JsonResponse({"notifications": [{"id": n.id, "title": n.title, "message": n.message, "created_at": n.created_at.isoformat()} for n in rows]})

@login_required
def notifications(request):
    return render(request, "notifications.html", {"notices": Notification.objects.filter(active=True).order_by("-created_at")[:30]})

def price_estimate(data):
    base = {"Toyota":850000,"Honda":720000,"Hyundai":620000,"Maruti":500000,"Tata":650000,"Kia":800000,"Mahindra":750000}.get(data["brand"], 600000)
    age = max(0, timezone.now().year - data["year"])
    fuel_bonus = {"EV":120000,"Hybrid":90000,"CNG":30000,"Diesel":20000,"Petrol":0}.get(data["fuel"], 0)
    auto_bonus = 45000 if data["transmission"] == "Automatic" else 0
    value = base - age*65000 - data["km_driven"]*1.25 + fuel_bonus + auto_bonus - (data["owner_count"]-1)*35000
    return max(90000, round(value/5000)*5000)

@login_required
def predict(request):
    result = None
    if request.method == "POST":
        form = PredictForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data; price = price_estimate(d)
            Prediction.objects.create(user=request.user, brand=d["brand"], model_name=d["model_name"], year=d["year"], km_driven=d["km_driven"], fuel=d["fuel"], transmission=d["transmission"], predicted_price=price)
            asking = d.get("asking_price"); verdict = None
            if asking:
                ratio = float(asking)/price
                verdict = "Good deal" if ratio < .9 else ("Fair deal" if ratio <= 1.1 else "Expensive")
            result = {"price":price,"low":round(price*.9,-3),"high":round(price*1.1,-3),"verdict":verdict}
    else:
        form = PredictForm()
    return render(request, "predict.html", {"form": form, "result": result})

@login_required
def compare(request):
    vehicles = Vehicle.objects.all()
    selected = []
    for key in ("a", "b"):
        vid = request.GET.get(key)
        if vid:
            selected.append(get_object_or_404(Vehicle, id=vid))
    query_a = request.GET.get("vehicle_a", "").strip()
    query_b = request.GET.get("vehicle_b", "").strip()
    research_links = []
    if query_a and query_b:
        q = quote_plus(f"{query_a} vs {query_b} India price mileage safety features review 2026")
        research_links = [
            {"label":"Google research", "url":f"https://www.google.com/search?q={q}"},
            {"label":"Google News", "url":f"https://www.google.com/search?tbm=nws&q={q}"},
        ]
    return render(request, "compare.html", {"vehicles":vehicles,"selected":selected,"query_a":query_a,"query_b":query_b,"research_links":research_links})

@login_required
def vehicle_scan(request):
    result = None
    if request.method == "POST":
        number = re.sub(r"[^A-Z0-9]", "", request.POST.get("vehicle_number", "").upper())
        photo = request.FILES.get("photo")
        if number:
            demo = {"KA01AB1234":{"owner":"Demo Owner","vehicle":"Hyundai Creta","fuel":"Petrol","status":"Active"},"KA05MN2020":{"owner":"Demo Owner 2","vehicle":"Tata Nexon","fuel":"Diesel","status":"Active"}}
            result = demo.get(number, {"owner":"Not available","vehicle":"No authorised record connected","fuel":"—","status":"Use official Parivahan/eChallan service"})
            VehicleLookup.objects.create(user=request.user, vehicle_number=number, result=result, source_label="Veeh AI demo data")
        elif photo:
            result = {"vehicle":"Photo received","owner":"Not available","status":"OCR is performed in your browser; enter the detected number to look up demo data."}
    return render(request, "vehicle_scan.html", {"result":result})

@login_required
def traffic(request):
    fines = Fine.objects.filter(user=request.user).order_by("-issued_on")
    sub = Subscription.objects.filter(user=request.user).first()
    show_payment = request.session.pop("show_payment_modal", False)
    return render(request, "traffic.html", {"fines":fines,"subscription":sub,"show_payment":show_payment})

@login_required
def subscribe(request):
    if request.method == "POST":
        if request.POST.get("confirm_demo"):
            Subscription.objects.update_or_create(user=request.user, defaults={"plan":"1 Year Demo Plan","amount":299,"active":True,"started_at":timezone.now()})
            request.session.pop("show_payment_modal", None)
            messages.success(request, "Demo subscription activated. No real money was charged.")
        else:
            request.session["show_payment_modal"] = True
        return redirect("traffic")
    return redirect("traffic")

@login_required
def pay_fine(request, fine_id):
    fine = get_object_or_404(Fine, id=fine_id, user=request.user)
    if request.method == "POST":
        fine.status = "Paid (Demo)"; fine.save()
        messages.success(request, "Demo payment completed. No real payment was processed.")
    return redirect("traffic")
