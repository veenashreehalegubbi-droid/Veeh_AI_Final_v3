from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
urlpatterns=[
 path("",views.home,name="home"),
 path("signup/",views.signup,name="signup"),
 path("verify-otp/",views.verify_otp,name="verify_otp"),
 path("login/",auth_views.LoginView.as_view(template_name="auth/login.html"),name="login"),
 path("logout/",auth_views.LogoutView.as_view(),name="logout"),
 path("password-reset/",auth_views.PasswordResetView.as_view(template_name="auth/password_reset.html"),name="password_reset"),
 path("password-reset/done/",auth_views.PasswordResetDoneView.as_view(template_name="auth/password_reset_done.html"),name="password_reset_done"),
 path("password-reset/confirm/<uidb64>/<token>/",auth_views.PasswordResetConfirmView.as_view(template_name="auth/password_reset_confirm.html"),name="password_reset_confirm"),
 path("password-reset/complete/",auth_views.PasswordResetCompleteView.as_view(template_name="auth/password_reset_complete.html"),name="password_reset_complete"),
 path("dashboard/",views.dashboard,name="dashboard"),
 path("profile/",views.profile,name="profile"),
 path("cars/",views.cars,name="cars"),
 path("cars/demo-launch/",views.demo_launch,name="demo_launch"),
 path("cars/notifications/",views.notifications,name="notifications"),
 path("api/notifications/",views.notification_feed,name="notification_feed"),
 path("predict/",views.predict,name="predict"),
 path("compare/",views.compare,name="compare"),
 path("vehicle-scan/",views.vehicle_scan,name="vehicle_scan"),
 path("traffic/",views.traffic,name="traffic"),
 path("traffic/subscribe/",views.subscribe,name="subscribe"),
 path("traffic/pay/<int:fine_id>/",views.pay_fine,name="pay_fine"),
]
