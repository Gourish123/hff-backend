from multiprocessing.managers import Token

from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import ( UserProfile , OrganizationUnit , RoleConfig , Menus )
from django.contrib.auth.models import Group
from .models import *
# Register your models here.

@admin.register(UserProfile)
class AdminUserProfile(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.first_name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    

@admin.register(OrganizationUnit)
class AdminOrganizationUnit(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.first_name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(UserLocationMapping)
class AdminUserLocationMapping(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.first_name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
    
@admin.register(RoleConfig)
class AdminRoleConfig(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.first_name"]
    list_filter = ['group__name']
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(GroupProfile)
class AdminGroupProfile(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["group__name"]
    list_filter = ['group__name']
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    




# Custom filter for MasterLookUp Table
class ParentFilter(admin.SimpleListFilter):
    title = 'By Parent'
    parameter_name = 'parent__id'

    def lookups(self, request, model_admin):
        return Menus.objects.filter(parent__isnull = True).values_list('id', 'name')

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(parent_id=self.value())

    
@admin.register(Menus)
class AdminMenus(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.first_name"]
    list_filter = (ParentFilter,)
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


# # VersionUpdate
# @admin.register(VersionUpdate)
# class AdminVersionUpdate(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = ["version_code" , "version_name"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]
    
# UserDeviceDetails
@admin.register(UserDeviceDetails)
class AdminUserDeviceDetails(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.username"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

# UserLoginLogoutActivity
@admin.register(UserLoginLogoutActivity)
class AdminUserLoginLogoutActivity(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["user.username"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

# Unregister default group table
admin.site.unregister(Group)

# Cutomize  django group table and add import_export fun
@admin.register(Group)
class GroupAdmin(ImportExportModelAdmin):
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(OTP)
class OTPAdmin(ImportExportModelAdmin):
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

@admin.register(StaffGoogleEmail)
class StaffGoogleEmailAdmin(ImportExportModelAdmin):
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]