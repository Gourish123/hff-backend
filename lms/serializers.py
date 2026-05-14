from rest_framework import serializers
from .models import *
from datetime import datetime
import pytz
from taggit.serializers import (TagListSerializerField,
                                TaggitSerializer)

# Content Details 
class ContentSerializer(TaggitSerializer,serializers.ModelSerializer):    
    content_type = serializers.SerializerMethodField(read_only = True)
    active = serializers.IntegerField(read_only=True) 
    tags = TagListSerializerField()
    class Meta:
        model = Content
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified',]

    def get_content_type(self, instance):
        content_type = ContentType.objects.get_for_model(instance)
        return content_type.model
        # return content_type.model_class().__name__ 
    
    # def get_app_level(self, instance):
    #     content_type = ContentType.objects.get_for_model(instance)
    #     app_label = content_type.app_label
    #     return app_label
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['description'] =  representation['description'] if representation['description'] else ""
        # representation['tags'] = instance.tags.names() if instance.tags else ""
        representation['tags'] = list(instance.tags.names()) if instance.tags else []
        return representation
    
# Content List Serializer
class ContentListSerializer(TaggitSerializer,serializers.ModelSerializer):    
    content_type = serializers.SerializerMethodField(read_only = True)
    active = serializers.IntegerField(read_only=True) 
    tags = TagListSerializerField()
    class Meta:
        model = Content
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified',]

    def get_content_type(self, instance):
        content_type = ContentType.objects.get_for_model(instance)
        return content_type.model
        # return content_type.model_class().__name__ 
    
    # def get_app_level(self, instance):
    #     content_type = ContentType.objects.get_for_model(instance)
    #     app_label = content_type.app_label
    #     return app_label
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['description'] =  representation['description'] if representation['description'] else ""
        # representation['tags'] = instance.tags.names() if instance.tags else ""
        representation['tags'] = list(instance.tags.names()) if instance.tags else []
        representation['version'] = instance.get_version_display()
        representation['type'] = instance.get_type_display()
        return representation

    # List of batches for project 
class BatchProjectSerializer(serializers.ModelSerializer):   
    # component = serializers.SerializerMethodField() 
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Batch
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified','tc' , 'external_trainer', 'pre_assessment','boundary' ,'post_assessment', 'fc']
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # representation['description'] =  representation['description'] if representation['description'] else ""
        # # representation['tags'] = instance.tags.names() if instance.tags else ""
        representation['tags'] = list(instance.tags.names()) if instance.tags else []
        representation['project'] = instance.project.name if representation['project'] else ""
        representation['component'] = instance.component.name if representation['component'] else ""
        return representation
    
# Batch listng
class BatchListSerializer(serializers.ModelSerializer):   
    component = serializers.SerializerMethodField() 
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Batch
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified','tc' ,'boundary','staff_count' ,'external_trainer', 'pre_assessment', 'post_assessment', 'fc']
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['description'] =  representation['description'] if representation['description'] else ""
        representation['tags'] = instance.tags.names() if instance.tags else []
        representation['tags'] = list(instance.tags.names()) if instance.tags else []
        representation['project'] = instance.project.name if representation['project'] else ""
        representation['proposed_start_date'] = representation['proposed_start_date']  if representation['proposed_start_date'] else ""
        return representation
    
    
    def get_component(self , instance):
        return instance.project.component.name
    
# Batch Details
class BatchDetailSerializer(serializers.ModelSerializer):   
    # project = serializers.SerializerMethodField() 
    # component = serializers.SerializerMethodField() 
    loc = serializers.SerializerMethodField() 
    active = serializers.IntegerField(read_only=True) 
    class Meta:
        model = Batch
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified','fc','boundary','tc' , 'external_trainer', 'pre_assessment', 'post_assessment', ]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['description'] =  representation['description'] if representation['description'] else ""
        representation['tags'] = list(instance.tags.names()) if instance.tags else []
        # representation['tc'] = representation['tc'] if representation['tc'] else 0
        # representation['external_trainer'] = representation['external_trainer'] if representation['external_trainer'] else 0
        # representation['pre_assessment'] = representation['pre_assessment'] if representation['pre_assessment'] else 0
        # representation['post_assessment'] = representation['post_assessment'] if representation['post_assessment'] else 0
        representation['project'] = instance.project.name if representation['project'] else ""
        representation['component'] = instance.component.id if representation['component'] else ""
        representation['staff_count'] = representation['staff_count'] if representation['staff_count'] else 0
        return representation

    # def get_component(self , instance):
    #     return instance.project.component.name
    
    def get_loc(self, instance):
        loc = []
        boundaries = Boundary.objects.filter(id__in=instance.boundary.values_list('id', flat=True)).select_related('parent__parent')
        
        for i in boundaries:
            loc.append({
                "b_id": i.id,
                "b_name": i.name,
                "d_id": i.parent.id if i.parent else "",
                "d_name": i.parent.name if i.parent else "",
                "s_id": i.parent.parent.id if i.parent and i.parent.parent else "",
                "s_name": i.parent.parent.name if i.parent and i.parent.parent else ""
            })
        return loc



# Batch Forms : add / edit
class BatchFormsSerializer(TaggitSerializer,serializers.ModelSerializer):   
    active = serializers.IntegerField(read_only=True) 
    tags = TagListSerializerField()
    class Meta:
        model = Batch
        # fields = '__all__'
        exclude = ['created', 'modified_by','modified','tc' ,'fc' ,'external_trainer', 'pre_assessment', 'post_assessment',]


    # def to_representation(self, instance):
    #     representation = super().to_representation(instance)
    #     # representation['description'] =  representation['description'] if representation['description'] else ""
    #     # # representation['tags'] = instance.tags.names() if instance.tags else ""
    #     # representation['tags'] = list(instance.tags.names()) if instance.tags else []
    #     return representation
    
