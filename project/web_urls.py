from django.urls import path
from .web_views import *

urlpatterns = [
    path('projects/', ProjectListAPIView.as_view(), name='project-list-details'),
    path('projects/save/', ProjectCreateUpdateApiViews.as_view(), name='project-add-edit'),
    # path('batch/', BatchListAPIView.as_view(), name='project-list-details'),

    path('list/<str:model_name>/', DynamicListAPIView.as_view(), name='dynamic-list-api'),


    # Dropwdown Component for : Project forms
    path('list/component/project/', ProjectComponentListView.as_view(), name='dynamic-list-api'),
    path('list/component/project/<int:id>/', ProjectComponentListView.as_view(), name='dynamic-list-api'),
    # Dropwdown Component for : Batch forms
    path('list/project/<int:id>/component/', ProjectBatchComponentListView.as_view(), name='project-component-list-api'),
    path('list/project/<int:id>/component/<int:b_id>/', ProjectBatchComponentListView.as_view(), name='project-component-list-api'),
    path('donor-view/', DonorListAPIView.as_view(), name='donor-view'),
    path('donor-add-edit/', DonorCreateUpdateAPIView.as_view(), name='donor-add-edit'),
    path('component-view/', ComponentListAPIView.as_view(), name='component-view'),
    path('component-add-edit/', ComponentCreateUpdateAPIView.as_view(), name='component-add-edit'),
    path('projdonor/', ProjectDonorListView.as_view(), name='projdonor-view'),
    path('projdonor-map/', ProjDonorMapAPIView.as_view(), name='projdonor-map'),
    path('pmapm-list/', ProjPmApmListView.as_view(), name='pmapm-view'),
    path('staff-mapping/', ProjPmApmMapAPIView.as_view(), name='staff-map')
]