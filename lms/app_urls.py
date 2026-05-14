from django.contrib import admin
from django.urls import path, include
from .androidapis import *

urlpatterns = [

    path('md/',MasterApi.as_view(), name='master-pull'),
    path('push/', PushApi.as_view(), name = 'push-api'),
    path('pull/', PullApi.as_view(), name = 'pull-api'),
    ]