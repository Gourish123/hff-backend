from django.urls import path
from .views import *

urlpatterns = [
    #### districts / Blocks #####
    path('get-districts/', get_districts, name='get_districts'),
    path('get-blocks/', get_blocks, name='get_blocks'),
    ##### Project #####
    path('project-list/', project_list, name='project-list'),
    path('project-view/<project_id>/', project_view, name='project-view'),
    path('project-add/', project_add, name='project-add'),
    path('project-add/<project_id>/', project_detail, name='project-add'),
    ##### Batch #####
    path('batch-list/<project_id>/', batch_list, name='batch-list'),
    path('batch-add/<int:project_id>/', batch_add, name='batch-add'),
    path('batch-detail/<int:project_id>/<int:batch_id>/', batch_detail, name='batch-detail'),
    path('batch-location-mapping/<int:project_id>/<int:batch_id>/', batch_location_mapping, name='batch-location-mapping'),
    # path('batch-location-mapping/<int:project_id>/<int:batch_id>/', batch_location_mapping, name='batch-location-mapping'),
    ##### Donor #####
    path('donor-add/<project_id>/', donor_add, name='donor-add'),
    ##### Staff #####
    path('staff-add/<project_id>', staff_add, name='staff-add'),
    ##### Batch Internal staff mapping #####
    path('internal-staff-mapping/<int:project_id>/<int:batch_id>/', internal_staff_mapping, name='internal-staff-mapping'),
]