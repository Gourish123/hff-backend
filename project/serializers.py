from rest_framework import serializers
from .models import *
from django.contrib.contenttypes.models import ContentType
from lms.models import Batch
from django.http import QueryDict

class ComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Component
        fields = ['id', 'name']

# For Component Dropdown for Project forms
class ProjectComponentSerializer(serializers.ModelSerializer):
    select = serializers.SerializerMethodField()
    class Meta:
        model = Component
        fields = ['id', 'name','select']


    def get_select(self, instance):
        value = 0 
        select = self.context.get("select")

        if select and instance.id in select:
            value = 1

        return value

#  Component   Details
class ComponentAPISerializer(serializers.ModelSerializer):
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Component
        # fields = ['id', 'name']
        exclude = ['created', 'modified_by','modified',]
    

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['descriptions'] =  representation['descriptions'] if representation['descriptions'] else ""
        representation['trainee_type'] =  representation['trainee_type'] if representation['trainee_type'] else 0
        return representation
    
class ComponentListSerializer(serializers.ModelSerializer):
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Component
        # fields = ['id', 'name']
        exclude = ['created', 'modified_by','modified',]
    

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['descriptions'] =  representation['descriptions'] if representation['descriptions'] else ""
        representation['trainee_type'] =  instance.trainee_type.name  if instance.trainee_type else ""
        return representation


class DonorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Donor
        fields = ['id', 'name']
    
class DonorAPISerializer(serializers.ModelSerializer):
    # content_type = serializers.SerializerMethodField(read_only = True)
    # active = serializers.IntegerField(read_only=True) 
    project = serializers.SerializerMethodField(read_only = True)
    class Meta:
        model = Donor
        # fields = ['id', 'name']
        exclude = ['created', 'modified_by','modified',]
    def get_content_type(self, instance):
        content_type = Donor.objects.get_for_model(instance)
        return content_type.model
    
    def get_project(self, instance):
        project_list = Project.objects.filter(donor__id = instance.id).values_list('name', flat=True)
        project_names_string = ", ".join(project_list)
        return project_names_string

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['contact_no'] =  representation['contact_no'] if representation['contact_no'] else ""
        return representation

class ProjectSerializer(serializers.ModelSerializer):
    component = serializers.SerializerMethodField()
    boundary = serializers.SerializerMethodField()
    beneficiary = serializers.SerializerMethodField()
    donor = serializers.SerializerMethodField()
    # content_type = serializers.SerializerMethodField(read_only = True)
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Project
        # fields = '__all__'
        exclude = ['created' , 'modified','descriptions', 'reporting_frequency', 'modified_by', 'pm', 'apm']

    # def get_content_type(self, instance):
    #     content_type = ContentType.objects.get_for_model(instance)
    #     return content_type.model
    
    def get_component(self, instance):
        if instance.component:
            return instance.component.values_list('name',flat= True)

    def get_boundary(self, instance):
        # Send list of location which mapped on Batch
        loc_list = (
                Boundary.objects
                .filter(batch__project=instance.id)
                .values_list('name', flat=True)
            )

        return loc_list

    def get_beneficiary(self, instance):

        return instance.component.values_list('trainee_type__name', flat=True)
    
    def get_donor(self, instance):
        return instance.donor.all().values_list('name', flat=True)
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['component'] =  representation['component'] if representation['component'] else []
        representation['beneficiary'] =  representation['beneficiary'] if representation['beneficiary'] else []
        representation['staff_count'] =  representation['staff_count'] if representation['staff_count'] else 0
        return representation

class ProjectDetailSerializer(serializers.ModelSerializer):
    # component = serializers.SerializerMethodField()
    boundary = serializers.SerializerMethodField()
    # beneficiary = serializers.SerializerMethodField()
    class Meta:
        model = Project
        fields = '__all__'
        # exclude = ['created' , 'modified' ,]

    # def get_component(self, instance):
    #     if instance.component:
    #         return instance.component.name if instance.component else ""

    def get_boundary(self, instance):
        return instance.boundary.all().values_list('name' , flat = True)

    # def get_beneficiary(self, instance):
    #     return instance.beneficiary.all().values_list('name', flat=True)

class ProjectFormsSerializer(serializers.ModelSerializer):
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Project
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified','boundary','donor','pm','apm']
    
    def clean(self):
        # Custom validation logic here
        if self.start_date > self.end_date:
            raise ValidationError("Start date cannot be after end date")
        return super().clean()

    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['descriptions'] =  representation['descriptions'] if representation['descriptions'] else ""
        representation['staff_count'] =  representation['staff_count'] if representation['staff_count'] else 0

        return representation
    
    
class ProjDonorAPISerializer(serializers.ModelSerializer):
    class Meta:
        model = Donor
        fields = ['id', 'name']

class ProjDonorMapSerializer(serializers.ModelSerializer):
    donors = serializers.PrimaryKeyRelatedField(queryset=Donor.objects.all(), many=True)

    class Meta:
        model = Project
        fields = ['id', 'donors']

    def update(self, instance, validated_data):
        donor_ids = validated_data.get('donors', [])
        instance.donor.clear()
        instance.donor.set(donor_ids)
        return instance
    
class PmApmAPISerializer(serializers.ModelSerializer):
    select = serializers.SerializerMethodField()
    class Meta:
        model = User
        fields = ['id', 'username', 'select']

    def get_select(self, instance):
        value = 0 
        pm = self.context.get("pm")
        apm = self.context.get("apm")

        if pm and instance.id in pm:
            value = 1
        if apm and instance.id in apm:
            value = 1
        return value

    

class ProjPmApmMapSerializer(serializers.ModelSerializer):
    pm = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True)
    apm = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True)

    class Meta:
        model = Project
        fields = ['id', 'pm', 'apm']

    def update(self, instance, validated_data):
        pm_ids = validated_data.get('pm', [])
        apm_ids = validated_data.get('apm', [])
        instance.pm.set(pm_ids)
        instance.apm.set(apm_ids)
        return instance
