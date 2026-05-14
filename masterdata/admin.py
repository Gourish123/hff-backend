from django.contrib import admin
from .models import *
from import_export.admin import ImportExportModelAdmin
# Register your models here.

class ParentFilterBoundary(admin.SimpleListFilter):
    title = 'By Parent'
    parameter_name = 'parent__id'

    def lookups(self, request, model_admin):
        return Boundary.objects.filter(parent__isnull = True).values_list('id', 'name')

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(parent_id=self.value())


@admin.register(Boundary)
class AdminBoundary(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["name"]
    list_filter = ["boundary_level" ,ParentFilterBoundary ]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(BoundaryLevel)
class AdminBoundaryLevel(ImportExportModelAdmin,admin.ModelAdmin):
    search_fields = ["name"]
    list_filter = ["name"]
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

# Custom filter for MasterLookUp Table
class ParentFilter(admin.SimpleListFilter):
    title = 'By Parent'
    parameter_name = 'parent__id'

    def lookups(self, request, model_admin):
        return MasterLookUp.objects.filter(parent__isnull = True).values_list('id', 'name')

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(parent_id=self.value())


@admin.register(MasterLookUp)
class MasterLookUpAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    list_display_links= ['id','name']
    search_fields = ["name",]
    # list_filter = ["parent",]
    list_filter = (ParentFilter,)
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    