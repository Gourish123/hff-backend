import traceback
import sys
import logging
import time
import pytz
from datetime import datetime
from project.models import Project
from lms.models import Batch , Component
from masterdata.models import Boundary , MasterLookUp
from rest_framework import serializers
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Group


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        # fields = '__all__'
        exclude = ['created' ,'descriptions', 'reporting_frequency', 'modified_by', 'pm', 'apm', 'component', 'boundary', 'donor','impact_team','partnership_team','spoc']

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        # try:
        #     collected_date = datetime.strptime(representation['collected_date'], '%Y-%m-%dT%H:%M:%S%z')
        # except:
        #     collected_date = datetime.strptime(representation['collected_date'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        # representation['collected_date'] = collected_date.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S')
        representation['staff_count'] = 0 if not representation['staff_count'] else representation['staff_count']
        representation['project_status'] = 0 if not representation['project_status'] else representation['project_status']
       
        return representation
    


class BatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Batch
        # fields = '__all__'
        exclude = ['created' , 'modified_by','fc','tc','post_assessment','pre_assessment','external_trainer','atc','staff_count',]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        # representation['staff_count'] = 0 if not representation['staff_count'] else representation['staff_count']
        representation['component'] = 0 if not representation['component'] else representation['component']
        representation['description'] = "" if not representation['description'] else representation['description']
        representation['proposed_end_date'] = "" if not representation['proposed_end_date'] else representation['proposed_end_date']
        return representation
    

class ComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Component
        # fields = '__all__'
        exclude = ['created', 'modified_by',]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
       
        return representation


class MasterLookUpSerializer(serializers.ModelSerializer):
    parent_slug = serializers.SerializerMethodField()
    class Meta:
        model = MasterLookUp
        exclude = ['created', 'modified_by','parent']

    def to_representation(self, instance):
        # Customize the representation here
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        return representation
    
    def get_parent_slug(self, instance):
        if instance.parent:
            return instance.parent.slug
        return None

    
    


class BoundarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Boundary
        exclude = ['created', 'modified_by',"temp_id","latitude","longitude","demo_scale","special_project","state_level"]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        representation['parent']= representation['parent'] if representation['parent'] else 0
        representation['region']= representation['parent'] if representation['region'] else 0
        representation['location_type']= representation['location_type'] if representation['location_type'] else 0
        return representation
    
