from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import *
from django.apps import apps
# Register your models here.

@admin.register(DataEntryLevel)
class DataEntryLevelAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'name']

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(SurveyDataEntryConfig)
class SurveyDataEntryConfigAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(LocationData)
class AdminLocationData(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["hamlet", "village"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(BeneficiaryType)
class AdminBeneficiaryType(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["name"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(Beneficiary)
class AdminBeneficiary(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["name", "uuid"]
    ordering = ["-created", "-id", "-modified"]
    list_filter = ['modified_by', ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]




@admin.register(Survey)
class AdminSurvey(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["name"]
    list_filter = ["periodicity", 'interface']

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(Block)
class AdminBlock(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["name"]
    list_filter = ["survey__name"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(Question)
class AdminQuestion(ImportExportModelAdmin, admin.ModelAdmin):
    list_filter = ['block', 'parent']
    search_fields = ["text"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(QuestionAutofill)
class QuestionAutofillAdmin(admin.ModelAdmin):
    list_display = ('id', 'question')  # Customize the displayed fields as needed
    search_fields = ["id", ]


@admin.register(Choice)
class AdminChoice(ImportExportModelAdmin, admin.ModelAdmin):
    filter_horizontal = ('skip_question',)
    list_filter = ["question__block__survey__name", "question__text"]
    search_fields = ["text"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(Language)
class LanguageAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'active', ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(QuestionLanguageTranslation)
class QuestionLanguageTranslationAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    # list_display = ('question', 'language', 'text')
    list_filter = ["language", ]
    search_fields = ["text", 'question']

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(ChoiceLanguageTranslation)
class ChoiceLanguageTranslationAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    # list_display = ('choice', 'language', 'text')
    list_filter = ["language", ]
    search_fields = ["text", 'choice']

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(JsonAnswer)
class JsonAnswerAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'name']
    search_fields = ["master_id", "master_uuid"]
    list_filter = ['user', 'survey']

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(ResponseFiles)
class ResponseFilesAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'name']
    search_fields = ["responce__id", ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(AppLabel)
class AppLabelAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'name']
    search_fields = ["name", ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(LabelLanguageTranslation)
class LabelLanguageTranslationAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'name']
    search_fields = ["name", ]
    list_filter = ["applabel__name", ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(MasterTranslation)
class MasterTranslationAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'text']
    search_fields = ["id", ]
    list_filter = ["content_type", ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


@admin.register(CandidateDetails)
class CandidateDetailsAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', 'text']
    search_fields = ["candidate_name", 'mobile_number']
    list_filter = ['batch' ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

@admin.register(CandidateReview)
class CandidateReviewAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["candidate__candidate_name", ]
    list_filter = ["candidate_id", ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]
    

@admin.register(VillageDetails)
class VillageDetailsAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id',]
    # search_fields = ["village_name",]
    # list_filter = ['batch' ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

@admin.register(VillageReview)
class VillageReviewAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    search_fields = ["village_name", ]
    # list_filter = ["villgae_id", ]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]

@admin.register(SyncErrorLog)
class SyncErrorLog(ImportExportModelAdmin, admin.ModelAdmin):
    list_display_links = ['id', ]
    search_fields = ["uuid", ]
    list_filter = ["user", "modified"]

    def get_list_display(self, request):
        return [field.name for field in self.model._meta.concrete_fields]


def register_app_models(app_label, admin_class):
    app_config = apps.get_app_config(app_label)
    for model in app_config.get_models():
        admin.site.register(model, admin_class)

# Register all models using the BaseAdmin class
# register_app_models('survey',BaseAdmin)