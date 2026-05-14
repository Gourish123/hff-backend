from enum import unique

from django.db import models
from django.contrib.auth.models import User , Group
from django.db.models import JSONField
from pygments.lexer import default
from simple_history.models import HistoricalRecords
from choices import *
from constants import OPTIONAL
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from masterdata.models import  Boundary , BaseContent , MasterLookUp
from taggit.managers import TaggableManager

class LocationData(BaseContent):
    """Table to Save DIfferent Locations based on Level."""

    zone = models.CharField("Zone",max_length=200)
    zone_code = models.PositiveIntegerField("Zone Code")
    region = models.CharField("Region",max_length=200)
    region_code = models.PositiveIntegerField("Region Code",**OPTIONAL)
    state = models.CharField("State",max_length=200)
    state_code = models.PositiveIntegerField("State Code",**OPTIONAL)
    district = models.CharField("District",max_length=200 ,**OPTIONAL)
    district_code = models.PositiveIntegerField("District Code",**OPTIONAL)
    cluster = models.CharField("Cluster",max_length=200,**OPTIONAL)
    cluster_code = models.PositiveIntegerField("Cluster Code",**OPTIONAL)
    block = models.CharField("Block",max_length=200,**OPTIONAL)
    block_code = models.PositiveIntegerField("Block Code",**OPTIONAL)
    gp = models.CharField("GP",max_length=200,**OPTIONAL)
    gp_code = models.PositiveIntegerField("GP Code",**OPTIONAL)
    village = models.CharField("Village",max_length=200,**OPTIONAL)
    village_code = models.PositiveIntegerField("Village Code",**OPTIONAL)
    hamlet = models.CharField("Hamlet",max_length=200)
    hamlet_code = models.PositiveIntegerField("hamlet Code",**OPTIONAL)
    boundary_level = models.IntegerField()
    location_type  = models.IntegerField(**OPTIONAL)




    def __str__(self):
        """Return Name."""
        return self.hamlet


class BeneficiaryType(BaseContent):
    name = models.CharField('Name', max_length=100)
    parent = models.ForeignKey('self', blank=True, null=True, on_delete=models.DO_NOTHING)
    code = models.PositiveIntegerField(unique=True)
    order = models.PositiveIntegerField()

    def __str__(self):
        return self.name

class Beneficiary(BaseContent):
    MODE_TYPE = ((0,'Offline'),(1,'Online'))
    b_type = models.ForeignKey(BeneficiaryType, on_delete=models.DO_NOTHING)
    name        = models.CharField("Name",max_length=200)
    collected_date =  models.DateTimeField()
    uuid        = models.CharField('UUID', max_length=100, unique=True)
    ui_type     = models.PositiveIntegerField("Unique Identifier Type",choices=IDENTIFIER_TYPES,**OPTIONAL)
    u_id        = models.CharField("Beneficiary Unique Id",max_length=200,**OPTIONAL)
    boundary      = models.ForeignKey(Boundary,on_delete=models.DO_NOTHING)
    parent = models.ForeignKey('self',on_delete=models.DO_NOTHING, **OPTIONAL)
    operator_details = models.JSONField(default=dict , **OPTIONAL)
    capturemode = models.PositiveIntegerField(choices=MODE_TYPE , **OPTIONAL)
    # gender = models.PositiveIntegerField( choices=GENDER_CHOICES , **OPTIONAL)
    age = models.FloatField(**OPTIONAL)
    dob= models.DateField(**OPTIONAL)
    # month = models.PositiveIntegerField(max_length = 2 , **OPTIONAL)
    # relation = models.PositiveIntegerField(choices=RELATION_CHOICES , **OPTIONAL)
    gender = models.ForeignKey(MasterLookUp, related_name='gender_choices' ,on_delete=models.DO_NOTHING, **OPTIONAL)
    relation = models.ForeignKey(MasterLookUp, related_name='relation_choices' ,on_delete=models.DO_NOTHING, **OPTIONAL)
    mother = models.ForeignKey('self',related_name='child_mother' ,on_delete=models.DO_NOTHING, **OPTIONAL)
    m_s = models.ForeignKey(MasterLookUp ,verbose_name="Mother Status",related_name='mother_status' ,on_delete=models.DO_NOTHING, **OPTIONAL)
    def __str__(self):
        return self.name




# Eg : data_entry_level : Beneficiary
class DataEntryLevel(BaseContent):
    name = models.CharField(max_length=250)
    slug = models.SlugField(max_length=255, unique=True)

    def __str__(self):
        # sets name as unicode
        return self.name



class Survey(BaseContent):
    #                                                     survey
    interface = models.IntegerField(choices=INTERFACE_TYPES, default=3)
    data_entry_level = models.ForeignKey(DataEntryLevel, on_delete=models.DO_NOTHING)
    name = models.CharField(max_length=100)
    slug = models.SlugField('slug', max_length=255, unique=True)
    order = models.PositiveIntegerField(default=0)
    periodicity = models.CharField('Periodicity', default='0', max_length=2, choices=PERIODICITY_CHOICES)
    report_code = models.CharField(unique=True, max_length=100)
    age_config = models.JSONField(default=dict, **OPTIONAL)
    rule_engine = models.JSONField(default=dict, **OPTIONAL)
    group = models.ManyToManyField(Group, )
    levels =models.CharField(max_length=200,verbose_name="Boundary Levels", **OPTIONAL)  #boundary level ids comma separated: 1,2,3
    labels =models.CharField(max_length=200,verbose_name="Boundary Labels", **OPTIONAL)  #comma separated boundary labels name eg : state,district,block

    #                                                         survey
    def __str__(self):
        # sets name as unicode
        return self.name


class Block(BaseContent):
    survey = models.ForeignKey(Survey, on_delete=models.DO_NOTHING)
    name = models.CharField(max_length=100)
    order = models.IntegerField(default=0)
    report_code = models.CharField(unique=True, max_length=100)

    def __str__(self):
        # sets name as unicode
        return "%s - %s --- (%s)" % (self.id, self.name, self.survey.name)

    class Meta:
        ordering = ['id']

    # Gets total Column span for the block in the listing  tabular view
    def get_total_colspan(self):
        questions = Question.objects.filter(active=2, block=self)
        quest = questions.filter(parent=None).exclude(qtype__in=["GD", "GH", "In"])
        tot_rows = quest.count()
        grid_question = Question.objects.filter(active=2, block=self, qtype__in=["GD", "GH", "In"])
        for i in grid_question:
            row_col = questions.filter(parent=i, is_row=True).count() * questions.filter(parent=i, is_row=False).count()
            tot_rows += row_col

        return tot_rows


class Question(BaseContent):
    block = models.ForeignKey(Block, on_delete=models.DO_NOTHING)
    qtype = models.CharField('Question Type', max_length=2, choices=QTYPE_CHOICES)
    text = models.CharField('Question Text', max_length=500)
    validation = models.IntegerField(choices=VALIDATION_CHOICES, blank=True, null=True)
    # quest_validation = models.CharField(max_length=100)
    order = models.IntegerField(null=True, blank=True)
    score = models.IntegerField(default=0)
    help_text = models.CharField(max_length=100, blank=True)
    mandatory = models.BooleanField(default=True)
    # language_code = JSONField(default=dict, **OPTIONAL)
    report_code = models.CharField(unique=True, max_length=100, blank=True, null=True)  # make mindotery
    max_value = models.CharField(max_length=255, blank=True, null=True)
    min_value = models.CharField(max_length=255, blank=True, null=True)
    validation_condition = models.CharField(choices=VALIDATION_CONDITIONS, max_length=255, blank=True, null=True)
    validation_message = models.CharField(max_length=255, blank=True, null=True)
    is_row = models.BooleanField(default=False)  # Previously, it was Is_Grid
    parent = models.ForeignKey('self', related_name='question_set', blank=True, null=True, on_delete=models.DO_NOTHING)
    single_upload = models.BooleanField(
        default=True)  # This is used for all file types (File (F) , images (I), videos (V),) By default, it's set to true, enabling handling of single or multiple file uploads.
    config = models.JSONField(default=dict, **OPTIONAL)
    api_json = models.JSONField(default=dict, **OPTIONAL)

    # name = models.CharField(max_length=250 , **OPTIONAL)
    # horizontal = models.BooleanField(default=False , **OPTIONAL)

    def __str__(self):
        #                                                         Question
        # sets name as unicode
        return "%s - %s --- (%s)" % (self.text, self.id, self.block.survey)
    
    def get_choices(self):
        choices = Choice.objects.filter(question__id=self.id)
        return choices

    def api_auto_fill(self):
        try:
            obj = QuestionAutofill.objects.get(question__id=self.id)
            auto_cal = {
                "question_ids": ",".join(str(q.id) for q in obj.question_auto_fill.all()) + ",",
                "operator": obj.operator
            }
        except:
            auto_cal = {}

        return auto_cal


class Choice(BaseContent):
    question = models.ForeignKey(Question, related_name='choices', on_delete=models.DO_NOTHING)
    text = models.CharField(('choice text'), max_length=500)
    order = models.IntegerField(null=True, blank=True)
    # language_code = JSONField(default=dict, **OPTIONAL)
    report_code = models.CharField(unique=True, max_length=100, blank=True, null=True)
    skip_question = models.ManyToManyField(Question, related_name='skip_question', blank=True, null=True)
    show_question = models.TextField(help_text="Provide comma separated questions class name", max_length=100,
                                     blank=True, null=True)
    hide_question = models.TextField(help_text="Provide comma separated questions class name", max_length=100,
                                     blank=True, null=True)

    def __str__(self):
        #                                                          choice
        # sets name as unicode
        try:
            return "%s || %s || %s" % (self.question.block.survey, self.question, self.text)
        except:
            return "%s || %s || %s" % (self.question.block.survey, self.question.id, self.text)

    class Meta:
        # Don't create a table in database
        # This table is abstract
        ordering = ('question', 'order')


class QuestionAutofill(BaseContent):
    question = models.OneToOneField(Question, on_delete=models.CASCADE)
    question_auto_fill = models.ManyToManyField(Question, blank=True, symmetrical=False,
                                                related_name="autofillquestion")
    operator = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return str(self.id)

#For tagging  if Form is  Child Based , Location etc.
class SurveyDataEntryConfig(BaseContent):
    survey = models.ForeignKey('survey', on_delete=models.DO_NOTHING)
    content_type = models.ForeignKey(ContentType, related_name="for_loc_bt_or_ft", on_delete=models.DO_NOTHING)
    object_id = models.PositiveIntegerField()
    genericForeignKey1 = GenericForeignKey('content_type', 'object_id')

    def __str__(self):
        return str(self.survey)

# For tagging Question translation text
class QuestionLanguageTranslation(BaseContent):
    question= models.ForeignKey('Question' , on_delete = models.DO_NOTHING)
    language = models.ForeignKey('Language' , on_delete = models.DO_NOTHING)
    text = models.CharField('Question Text', max_length=500)

    class Meta:
        unique_together = ('question', 'language')

# For tagging Choice translation text
class ChoiceLanguageTranslation(BaseContent):
    choice= models.ForeignKey('Choice' , on_delete = models.DO_NOTHING)
    language = models.ForeignKey('Language' , on_delete = models.DO_NOTHING)
    text = models.CharField(('choice text'), max_length=500)

    class Meta:
        unique_together = ('choice', 'language')


# For saving Respoce data
class JsonAnswer(BaseContent):
    INTERFACE_TYPES = (('0', 'Web'), ('1', 'App'), ('2', 'Imported'))
    MODE_TYPE = ((0, 'Offline'), (1, 'Online'))
    user = models.ForeignKey(User, related_name='jsonanswers', verbose_name=('jsonuser'), blank=True, null=True,
                             on_delete=models.DO_NOTHING)
    survey = models.ForeignKey(Survey, on_delete=models.DO_NOTHING)
    boundary = models.ForeignKey(Boundary, related_name='least_loc', blank=True, null=True, on_delete=models.DO_NOTHING)
    creation_key = models.CharField(max_length=100, unique=True, **OPTIONAL)
    collected_date = models.DateTimeField(blank=True, null=True)
    response = JSONField(default=dict)
    cluster = JSONField(default=dict)
    periodicity = models.CharField(max_length=60, blank=True, null=True)
    master_id = models.PositiveIntegerField(blank=True, null=True)  # primary key of beneficiary
    master_uuid = models.CharField(max_length=100, **OPTIONAL)  # uuid of beneficiary
    interface = models.CharField(choices=INTERFACE_TYPES, default=0, max_length=2)
    operator_details = models.JSONField(default=dict, **OPTIONAL)
    capturemode = models.PositiveIntegerField(choices=MODE_TYPE, **OPTIONAL)
    status = models.PositiveIntegerField(choices=RESPONSE_STATUS, default=1)
    def __str__(self):
        # Unicode for answer
        return str(self.id) + "__" + str(self.survey) + '__' + str(self.user)


# for storing Responce file data , image , video
class ResponseFiles(BaseContent):
    response_image = models.FileField(upload_to='response/%Y/%m/%d', blank=True, null=True)
    question = models.ForeignKey(Question, blank=True, null=True, on_delete=models.DO_NOTHING)
    # content_type = models.ForeignKey(ContentType, blank=True, null=True,on_delete=models.DO_NOTHING)
    # object_id = models.PositiveIntegerField(blank=True, null=True)
    # content_object = GenericForeignKey('content_type', 'object_id')
    responce = models.ForeignKey(JsonAnswer, blank=True, null=True, on_delete=models.CASCADE)
    creation_key = models.CharField('UUID', unique=True, max_length=100, blank=True, null=True)
    # approve = models.BooleanField(default=False)
    # reject = models.BooleanField(default=False)
    index = models.CharField(max_length=10, blank=True, null=True)

    def __str__(self):
        return str(self.id)

class Assessment(BaseContent):
    #                                                     survey
    name = models.CharField(max_length=100)
    slug = models.SlugField('slug', max_length=255, unique=True)
    order = models.PositiveIntegerField(default=0)

    #                                                         survey
    def __str__(self):
        # sets name as unicode
        return self.name




class MasterQuestion(BaseContent):
    # assessment = models.ForeignKey(Assessment, on_delete=models.DO_NOTHING)
    qtype = models.CharField('Question Type', max_length=2,choices=QTYPE_CHOICES)
    text = models.CharField('Question Text', max_length=500)
    validation = models.IntegerField(choices=VALIDATION_CHOICES,blank=True, null=True)
    order = models.IntegerField(null=True, blank=True)
    help_text = models.CharField(max_length=100, blank=True)
    mandatory = models.BooleanField(default=True)
    report_code = models.CharField(unique= True,  max_length=100, blank=True, null=True) # make mindotery
    max_value = models.CharField(max_length=255, blank=True, null=True)
    min_value = models.CharField(max_length=255, blank=True, null=True)
    validation_condition = models.CharField(choices=VALIDATION_CONDITIONS,max_length=255, blank=True, null=True)
    validation_message = models.CharField(max_length=255, blank=True, null=True)
    is_row = models.BooleanField(default=False) # Previously, it was Is_Grid
    parent = models.ForeignKey('self', blank=True, null=True,on_delete=models.DO_NOTHING)
    single_upload = models.BooleanField(default=True) # This is used for all file types (File (F) , images (I), videos (V),) By default, it's set to true, enabling handling of single or multiple file uploads.
    config = models.JSONField(default=dict,**OPTIONAL)
    score= models.IntegerField(default=0 , **OPTIONAL )
    tags = TaggableManager() #newly added field
    
    def __str__(self):
        #                                                         Question
        # sets name as unicode
        return "%s - %s" % (self.text, self.report_code,)
    
    def api_auto_fill(self):
        try:
            obj = QuestionAutofill.objects.get(question__id = self.id)
            auto_cal = {
            "question_ids": ",".join(str(q.id) for q in obj.question_auto_fill.all()) + ",",
            "operator": obj.operator
            }
        except:
            auto_cal= {}
   
        return auto_cal

        

class MasterChoice(BaseContent):
    # CORRECT_ANSWER = ((1,"TRUE"),(2,"FALSE"),(3,"NONE OF THE ABOVE"))
    question      = models.ForeignKey(MasterQuestion, related_name='choices', on_delete=models.DO_NOTHING)
    text          = models.CharField(('choice text'), max_length=500)
    order         = models.IntegerField(null=True, blank=True)
    # language_code = JSONField(default=dict, **OPTIONAL)
    report_code   = models.CharField(unique=True , max_length=100, blank=True, null=True)
    skip_question = models.ManyToManyField(MasterQuestion, related_name='skip_question',blank=True,null=True)
    correct_answer = models.IntegerField(choices=CORRECT_ANSWER , default=0)
    # def __str__(self):
    #     #                                                          choice
    #     # sets name as unicode
    #     try:
    #         return "%s || %s || %s" % (self.question.block.survey, self.question, self.text)
    #     except:
    #         return "%s || %s || %s" % (self.question.block.survey, self.question.id, self.text)

    class Meta:
        # Don't create a table in database
        # This table is abstract
        ordering = ('question', 'order')



# For List of language 
class Language(BaseContent):
    name = models.CharField(max_length = 100)
    code = models.CharField(max_length = 50)

    def __str__(self):
        return str(self.name)
class AppLabel(BaseContent):
    name = models.CharField(max_length=255,unique=True)

    def __str__(self):
        return self.name
    
class LabelLanguageTranslation(BaseContent):
    applabel = models.ForeignKey(AppLabel,on_delete=models.DO_NOTHING)
    text = models.CharField(max_length=255)
    language = models.ForeignKey(Language,on_delete=models.DO_NOTHING)


# Common Master table for Translation for diffrent table
class MasterTranslation(BaseContent):
    text = models.TextField(max_length=255) # for store translated Text
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    content_object = GenericForeignKey('content_type', 'object_id')

    class Meta:
        # Define unique together constraint for lang, object_id, and content_type
        unique_together = ('language', 'object_id', 'content_type')

# For store error log during sync
class SyncErrorLog(BaseContent):
    ERROR_TYPE_CHOICES = (
        ('Response', 'Response'),
        ('Candidate', 'Candidate'),
    )

    error_msg = models.TextField(verbose_name="API Error Message")
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name="sync_log_user")
    parameter = models.TextField(verbose_name="Request Parameters (POST Data)")
    type = models.CharField(max_length=20, choices=ERROR_TYPE_CHOICES, verbose_name="Error Type")
    uuid = models.CharField(max_length=255, verbose_name="UUID")

    def __str__(self):
        return f"{self.error_msg} - {self.uuid}"


# ----------HFF ONLY OTHER MODELS------------------

# from lms.models import 
class AssessmentQuestion(BaseContent):
    assessment = models.ForeignKey(Assessment, on_delete=models.DO_NOTHING )
    question = models.ForeignKey(MasterQuestion, on_delete=models.DO_NOTHING ) #for role = CHE  , limit_choices_to={'groups__name': 'CHE'}
    order    = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.assessment}"



class TraineeAssessment(models.Model):
    STATUS_CHOICES = [
        (1, 'Completed'),
        (2, 'Pending'),
        (3, 'Partial'),
        (4, 'In Progress'),
    ]
    trainee = models.ForeignKey(User, on_delete=models.CASCADE ) #for role = CHE  , limit_choices_to={'groups__name': 'CHE'}
    assessment_id = models.ForeignKey(Assessment, on_delete=models.CASCADE)
    session_id = models.ForeignKey("lms.TopicSession", on_delete=models.CASCADE, **OPTIONAL)
    start_date = models.DateField( **OPTIONAL)
    end_date = models.DateField(**OPTIONAL)
    status = models.IntegerField(choices=STATUS_CHOICES)
    score = models.PositiveIntegerField()

    class Meta:
        unique_together = ('trainee', 'assessment_id', 'session_id')


class TraineeAssessmentAnswer(models.Model):
    trainee_assessment = models.ForeignKey(TraineeAssessment, on_delete=models.CASCADE)
    response = models.ForeignKey(MasterChoice, on_delete=models.CASCADE)
    remark = models.CharField(max_length=500,**OPTIONAL)
    question = models.ForeignKey(MasterQuestion, on_delete=models.CASCADE)
    score = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('response', 'trainee_assessment', 'question')


#---------------- candidate Selecttion --------------

class CandidateDetails(BaseContent):
    uuid          = models.CharField('UUID', max_length=100, unique=True)
    user          = models.OneToOneField(User,related_name='candidate_profile',on_delete=models.CASCADE,**OPTIONAL)
    batch          = models.ForeignKey("lms.Batch",on_delete=models.DO_NOTHING)
    village       = models.ForeignKey(Boundary, on_delete=models.DO_NOTHING)
    submission_date = models.DateField()
    mobile_number = models.CharField(max_length=20,unique=True)
    candidate_name  = models.CharField(max_length=100)
    ng_score = models.IntegerField(default=0)
    overall_score = models.IntegerField(default=0)
    approval_status = models.IntegerField(choices=RECOMMENDED_CHOICES, default=1)
    response = JSONField(default=dict)
    operator_details = JSONField(default=dict)
    def __str__(self):
        return f"{self.candidate_name}"

class CandidateReview(BaseContent):
    candidate = models.ForeignKey(CandidateDetails, on_delete=models.CASCADE)
    reviewer = models.ForeignKey(User,related_name="candidate_reviewer_user" ,on_delete=models.DO_NOTHING)
    reviewer_role = models.ForeignKey(Group, on_delete=models.DO_NOTHING)
    timestamp = models.DateTimeField(auto_now_add=True) # nee dto remove
    remark = models.CharField(max_length=500 , **OPTIONAL)
    status = models.IntegerField(choices=RECOMMENDED_CHOICES)

    def __str__(self):
        return f"Review for {self.candidate} by {self.reviewer}"


# Village selections
class VillageDetails(BaseContent):
    uuid          = models.CharField('UUID', max_length=100, unique=True)
    village       = models.OneToOneField(Boundary, on_delete=models.DO_NOTHING)
    submission_date = models.DateField()
    approval_status = models.IntegerField(choices=VILLAGE_RECOMMENDED_CHOICES, default=1)
    response = JSONField(default=dict)
    operator_details = JSONField(default=dict)
    # def __str__(self):
    #     return f"{self.village_name}"

class VillageReview(BaseContent):
    village = models.ForeignKey(VillageDetails, on_delete=models.CASCADE)
    reviewer = models.ForeignKey(User,related_name="village_reviewer_user" ,on_delete=models.DO_NOTHING)
    reviewer_role = models.ForeignKey(Group, on_delete=models.DO_NOTHING)
    timestamp = models.DateTimeField(auto_now_add=True)
    remark = models.CharField(max_length=500 , **OPTIONAL)
    status = models.IntegerField(choices=VILLAGE_RECOMMENDED_CHOICES)

    # def __str__(self):
    #     return f"Review for {self.village_name} by {self.reviewer}"