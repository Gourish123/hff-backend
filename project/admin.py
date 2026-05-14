from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import *
# Register your models here.


@admin.register(Component)
class AdminComponent(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(Donor)
class AdminDonor(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(Project)
class AdminProject(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
# @admin.register(ProjectAPM)
# class AdminProjectAPM(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = ["name"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]
    