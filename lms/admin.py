from collections.abc import Sequence
from django.contrib import admin
from django.http import HttpRequest
from .models import *
from import_export.admin import ImportExportModelAdmin
# Register your models here.

# from django.apps import apps
# class BaseAdmin(ImportExportModelAdmin, admin.ModelAdmin):
#     search_fields = ["name"]

#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]
    


# def register_app_models(app_label, admin_class):
#     app_config = apps.get_app_config(app_label)
#     for model in app_config.get_models():
#         admin.site.register(model, admin_class)

# # Register all models using the BaseAdmin class
# register_app_models('lms',BaseAdmin)


# @admin.register(Batch)
# class AdminBatch(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = ["batch_name" , "id" , "project__name"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]


# @admin.register(Trainer)
# class AdminTrainer(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = ["name" , "id"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]


# @admin.register(BatchUser)
# class AdminBatchUser(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = ["batch__batch_name", "user__first_name", "user__last_name"  , "id" , "project__name"]
#     list_filter= ["batch__batch_name"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]


# @admin.register(ExternalTrainer)
# class AdminExternalTrainer(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = ["et_name" , "id"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]

# @admin.register(AssessmentType)
# class AdminAssessmentType(ImportExportModelAdmin,admin.ModelAdmin):
#     search_fields = [ "id" ]
#     list_filter= ["a_type"]
#     def get_list_display(self, request):
#         return [field.name for field in self.model._meta.concrete_fields]


@admin.register(Batch)
class Batch(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["id","batch_name",]
    list_filter = ["project","component","atc","external_trainer","post_assessment"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(BatchTrainee)
class BatchTraineeAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["id","batch__name"]  # Assuming 'name' is a field in Batch

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
    
@admin.register(Trainer)
class Trainer(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=["id","name"]
    list_filter=["approved_by"]
    
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(Module)
class Module(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=["id","name"]
    
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

@admin.register(ModuleTopic)
class ModuleTopic(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=["id","name"]
    list_filter=["pre_assessment","post_assessment","module"]
    
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(TopicSession)
class TopicSession(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["id","name"]
    list_filter = ["pre_assessment", "post_assessment"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(Content)
class Content(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=["id","name"]
    
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(ResourceMaterial)
class ResourceMaterial(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=["name","content__name"]
    list_filter=["content_type"]
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(Mode)
class Mode(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=['id','name']
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]

@admin.register(SessionType)
class SessionType(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=['id','name']
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(TeachingAids)
class TeachingAids(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=['id','name']
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]
    
    
@admin.register(Assest)
class Assest(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=['id','name']
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(TrainingMaster)
class TrainingMaster(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields=['id','name']
    list_filter=['component','topic','module']
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(TrainingDetails)
class TrainingDetails(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ['id','training_plan__name']
    # list_filter=['component','topic','module']
    
    def get_list_display(self,request):
        return [field.name for field in self.model._meta.concrete_fields]
    
@admin.register(Program)
class Program(ImportExportModelAdmin):
    search_fields = ['id','name']
    
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]