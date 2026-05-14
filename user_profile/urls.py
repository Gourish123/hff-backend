"""
URL configuration for convene project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path ,include
from.views import LoginAPIView,RefreshTokenView , LogoutView , VersionReleaseNote , syncdevicedetails , AppRoles , generate_otp_view , verify_otp_view,GoogleSignInView
urlpatterns = [
    path('app-login/', LoginAPIView.as_view(), name='login'),
    path('token/refresh/', RefreshTokenView.as_view(), name='refresh-token'),
    path('app-logout/', LogoutView.as_view(), name='logout'),
    path('sync-devicedetail/', syncdevicedetails, name='sync-devicedetail'),
    path('version-release/', VersionReleaseNote.as_view(), name='version-release-note'),
    path('app-roles/', AppRoles.as_view(), name='app-roles'),
    path('generate-otp/', generate_otp_view, name='otp-generate'),
    path('verify-otp/', verify_otp_view, name='verify-otp'),
    path('google-login/', GoogleSignInView.as_view(), name='google-login'),

]
