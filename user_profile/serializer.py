from rest_framework import serializers
from .models import Menus, RoleConfig, UserProfile, UserLocationMapping
from datetime import datetime
import pytz
from django.contrib.auth.models import User ,auth



class RoleConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleConfig
        # fields = '__all__'
        exclude = ['created', 'modified_by', 'active', 'id','modified','group' , 'menu']



class MenusSerializer(serializers.ModelSerializer):

    class Meta:
        model = Menus
        # fields = '__all__'
        exclude = ['created', 'modified_by','parent','active','modified','backend_link','inner_display']


    def to_representation(self, instance):
        # import ipdb;ipdb.set_trace()
        data = super().to_representation(instance)
        user_role_id = self.context.get('role_id', None)
        user_permission = self.context.get('perm', {})
        menu_ids = self.context.get('menu_ids', {})
        data['perm'] = user_permission.get(instance.slug,{})
        data['child_menu'] = instance.get_sub_menus({'per':user_permission,"columns": self.get_fields().keys(),'menu_ids':menu_ids})

        return data

# import datetime
# class UserSerializer(serializers.ModelSerializer):
#     last_login = serializers.SerializerMethodField()
#     groups = serializers.SerializerMethodField()

#     class Meta:
#         model = User
#         fields = ['username', 'email', 'is_active', 'last_login', 'groups']

#     def get_last_login(self, obj):
#         if obj.last_login:
#             # Convert to IST (Indian Standard Time)
#             ist_offset = datetime.timedelta(hours=5, minutes=30)
#             last_login_ist = obj.last_login + ist_offset
#             return last_login_ist.strftime('%Y-%m-%d')
#         return None

#     def get_groups(self, obj):
#         # Fetch all groups the user belongs to
#         groups = obj.groups.all()
#         return [group.name for group in groups] if groups.exists() else []

import datetime
from rest_framework import serializers
from django.contrib.auth.models import User, Group

# class UserSerializer(serializers.ModelSerializer):
#     last_login = serializers.SerializerMethodField()
#     groups = serializers.SerializerMethodField()

#     class Meta:
#         model = User
#         fields = ['username', 'email', 'is_active', 'last_login', 'groups']

#     def get_last_login(self, obj):
#         if obj.last_login:
#             # Convert to IST (Indian Standard Time)
#             ist_offset = datetime.timedelta(hours=5, minutes=30)
#             last_login_ist = obj.last_login + ist_offset
#             return last_login_ist.strftime('%Y-%m-%d')
#         return None

#     def get_groups(self, obj):
#         # Fetch all groups the user belongs to
#         groups = obj.groups.all()
#         return [group.name for group in groups] if groups.exists() else []


class UserSerializer(serializers.ModelSerializer):
    last_login = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    # name = serializers.SerializerMethodField()
    contact_number = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id','username', 'first_name','last_name', 'email', 'is_active', 'last_login', 'role', 'contact_number']

    def get_last_login(self, obj):
        if obj.last_login:
            ist = pytz.timezone('Asia/Kolkata')
            last_login_utc = obj.last_login.replace(tzinfo=pytz.utc)
            last_login_ist = last_login_utc.astimezone(ist)
            return last_login_ist.strftime('%Y-%m-%d at %I:%M %p')
        return None

    def get_role(self, obj):
        groups = obj.groups.all()
        if groups.exists():
            return groups.first().id
        return None
    
    # def get_name(self, obj):
    #     return f"{obj.first_name} {obj.last_name}"
    
    def get_contact_number(self, obj):
        user_profile = UserProfile.objects.filter(user=obj).first()
        return user_profile.contact_number if user_profile else None
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['last_login'] =  representation['last_login'] if representation['last_login'] else ""
        representation['contact_number'] =  representation['contact_number'] if representation['contact_number'] else ""
        return representation
    
class UserListSerializer(serializers.ModelSerializer):
    last_login = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    # name = serializers.SerializerMethodField()
    contact_number = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id','username', 'first_name','last_name', 'email', 'is_active', 'last_login', 'role', 'contact_number']

    def get_last_login(self, obj):
        if obj.last_login:
            ist = pytz.timezone('Asia/Kolkata')
            last_login_utc = obj.last_login.replace(tzinfo=pytz.utc)
            last_login_ist = last_login_utc.astimezone(ist)
            return last_login_ist.strftime('%Y-%m-%d at %I:%M %p')
        return None

    def get_role(self, obj):
        groups = obj.groups.all()
        if groups.exists():
            return groups.first().name
        return None
    
    # def get_name(self, obj):
    #     return f"{obj.first_name} {obj.last_name}"
    
    def get_contact_number(self, obj):
        user_profile = UserProfile.objects.filter(user=obj).first()
        return user_profile.contact_number if user_profile else None
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['last_login'] =  representation['last_login'] if representation['last_login'] else ""
        representation['contact_number'] =  representation['contact_number'] if representation['contact_number'] else ""
        return representation

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['contact_number']

class UserRolelistSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username',]

    


class UserFormsSerializer(serializers.ModelSerializer):
    contact_number = serializers.CharField(write_only=True)
    group_id = serializers.IntegerField(write_only=True)  

    class Meta:
        model = User
        fields = ['id','username', 'first_name', 'last_name', 'email', 'contact_number', 'group_id']

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        user_profile = UserProfile.objects.get(user=instance)
        representation['contact_number'] = user_profile.contact_number
        representation['group_id'] = instance.groups.first().id if instance.groups.exists() else None
        return representation

    def create(self, validated_data):
        contact_number = validated_data.pop('contact_number', None)
        group_id = validated_data.pop('group_id', None)  
        
        user = User(**validated_data)
        user.set_password('default@123')
        user.save()
        
        if contact_number:
            UserProfile.objects.create(user=user, contact_number=contact_number)

        if group_id:
            try:
                group = Group.objects.get(id=group_id)  
                user.groups.add(group)
            except Group.DoesNotExist:
                raise serializers.ValidationError(f"Group with ID '{group_id}' does not exist")

        return user

    def update(self, instance, validated_data):
        contact_number = validated_data.pop('contact_number', None)
        group_id = validated_data.pop('group_id', None)  

        instance.username = validated_data.get('username', instance.username)
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.email = validated_data.get('email', instance.email)
        instance.save()

        if contact_number:
            UserProfile.objects.update_or_create(
                user=instance, defaults={'contact_number': contact_number})

        if group_id:
            try:
                group = Group.objects.get(id=group_id)  
                instance.groups.set([group])
            except Group.DoesNotExist:
                raise serializers.ValidationError(f"Group with ID '{group_id}' does not exist")

        return instance
    
class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name']

class UserLocationMappingSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    id = serializers.SerializerMethodField()
    class Meta:
        model = UserLocationMapping
        exclude = ['boundary', 'created', 'modified_by', 'modified','active','user']
    
    def get_name(self, instance):
        return instance.boundary.name or  None
    
    def get_id(self,instance):
        return instance.boundary.id or  None
    

from masterdata.models import Boundary
class UserBoundarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Boundary
        # exclude = ['boundary', 'created', 'modified_by', 'modified','active','user']
        fields = ['id','name']