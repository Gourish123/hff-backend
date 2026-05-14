from django.contrib import admin
from django.urls import path ,include
from .web_views import *
urlpatterns = [
    
    path('boundary/<level>/', BoundaryApiView.as_view(), name='boundary-list'),
    path('boundary/<level>/<parent_id>/', BoundaryApiView.as_view(), name='boundary-list'),
    path('district/', DistrictApiView.as_view(), name='distrist-list'),
    path('block/', BlockApiView.as_view(), name='block-list'),
    path('lookups/', MAsterlookupAPIView.as_view(), name='lookups'),
    path('choice/lookups/', ChoiceLookupAPIView.as_view(), name='lookups'),
    path('activate/<str:model_name>/<int:pk>/', ModelActivationView.as_view(), name='model-activation')
    # path('vision-center/', VisionCenterApiView.as_view(), name='vision-center-list'),

]