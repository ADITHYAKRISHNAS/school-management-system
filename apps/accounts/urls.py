from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
        path("login/",auth_views.LoginView.as_view(template_name="accounts/login.html",redirect_authenticated_user=True,),name="login",),
        path("logout/", auth_views.LogoutView.as_view(), name="logout"),
        path("users/", views.user_list, name="user_list"),
        path("password/change/", views.SMSPasswordChangeView.as_view(), name="password_change"),
        path("users/<int:user_id>/reset-password/", views.reset_password, name="reset_password"),
        path("users/new/", views.user_create_choose, name="user_create_choose"),
        path("users/new/<str:role>/", views.user_create, name="user_create"),        
]