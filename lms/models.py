from typing import Any
from django.db import models
from masterdata.models import BaseContent, Boundary
from django.contrib.auth.models import User
from project.models import Project, Component
from constants import OPTIONAL
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from project.models import Component
from taggit.managers import TaggableManager
from survey.models import Assessment
from choices import *


# class Tags(BaseContent):
#     name = models.CharField(max_length=255)


class Batch(BaseContent):
    batch_name = models.CharField(max_length=255, unique=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, **OPTIONAL)
    # launch_date = models.DateField(**OPTIONAL)
    # completion_date = models.DateField(**OPTIONAL)
    # head_count = models.IntegerField(**OPTIONAL)
    boundary = models.ManyToManyField(Boundary)  # later we will use through table
    proposed_start_date = models.DateField(**OPTIONAL)
    proposed_end_date = models.DateField(**OPTIONAL)
    description = models.CharField(max_length=500, **OPTIONAL)
    component = models.ForeignKey(Component, on_delete=models.DO_NOTHING, **OPTIONAL)
    tags = TaggableManager()
    staff_count = models.IntegerField(**OPTIONAL, default=0)
    fc = models.ManyToManyField(User, limit_choices_to={'groups__name': 'FC'}, related_name='fc_batches', **OPTIONAL)
    tc = models.ManyToManyField(User, limit_choices_to={'groups__name': 'TC'}, related_name='tc_batch', **OPTIONAL)
    atc = models.ForeignKey(User, related_name='atc_batch', on_delete=models.DO_NOTHING, **OPTIONAL)
    external_trainer = models.ForeignKey('Trainer', on_delete=models.DO_NOTHING, **OPTIONAL)
    pre_assessment = models.ForeignKey(Assessment, related_name="batch_pre_assessment", **OPTIONAL,
                                       on_delete=models.DO_NOTHING)
    post_assessment = models.ForeignKey(Assessment, **OPTIONAL, on_delete=models.DO_NOTHING)
    status = models.CharField(max_length=50, default='ongoing')
    others = models.ManyToManyField(User, related_name='others', blank=True)

    def __str__(self):
        return self.batch_name


class BatchTrainee(BaseContent):
    batch = models.ForeignKey(Batch, on_delete=models.DO_NOTHING, related_name='batch_che')
    user = models.ForeignKey(User, related_name='batch_candidate', on_delete=models.CASCADE)  # candidate CHE / Trainee
    remark = models.CharField(max_length=255, **OPTIONAL)
    obtain_score = models.PositiveIntegerField(**OPTIONAL)
    total_score = models.PositiveIntegerField(**OPTIONAL)
    tc_remark = models.CharField(max_length=255, **OPTIONAL)
    apm_remark = models.CharField(max_length=255, **OPTIONAL)
    tc_recommendation = models.BooleanField(default=False, **OPTIONAL)
    apm_recommendation = models.BooleanField(default=False, **OPTIONAL)

    class Meta:
        unique_together = ('batch', 'user')  # OneToMany


class Trainer(BaseContent):
    TRAINER_TYPE_CHOICES = [
        (1, 'Internal'),
        (2, 'External'),
    ]
    name = models.CharField(max_length=200)
    approved_by = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='trainer_approved_by', **OPTIONAL)
    descriptions = models.CharField(max_length=500, **OPTIONAL)
    contact_number = models.CharField(max_length=15)
    cv = models.FileField(upload_to='cvs/')
    topic = models.ManyToManyField('ModuleTopic')
    trainer_type = models.IntegerField(choices=TRAINER_TYPE_CHOICES)
    pm_approved = models.IntegerField(choices=YES_NO_CHOICE, default=0)


# class AssessmentType(BaseContent):
#     ASSESSMENT_CHOICES = (
#         (1, 'Pre Assessment'),
#         (2, 'Post Assessment'),
#     )

#     a_type = models.IntegerField(choices=ASSESSMENT_CHOICES)
#     is_enabled = models.BooleanField(default=False)
#     content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
#     object_id = models.PositiveIntegerField()
#     content_object = GenericForeignKey('content_type', 'object_id')

#     def __str__(self):
#         return f"{self.get_type_display()} -- {self.content_type}"


class Module(BaseContent):
    code = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    description = models.CharField(max_length=500, **OPTIONAL)
    pre_assessment = models.ForeignKey(Assessment, related_name='module_pre_assessment', **OPTIONAL,
                                       on_delete=models.DO_NOTHING)
    post_assessment = models.ForeignKey(Assessment, related_name='module_post_assessment', **OPTIONAL,
                                        on_delete=models.DO_NOTHING)
    # topics = models.ManyToManyField('Topic' )


class ModuleTopic(BaseContent):
    code = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    description = models.CharField(max_length=500, **OPTIONAL)
    module = models.ForeignKey(Module,on_delete=models.DO_NOTHING)
    pre_assessment = models.ForeignKey(Assessment, related_name='topic_pre_assessment', **OPTIONAL,on_delete=models.DO_NOTHING)
    post_assessment = models.ForeignKey(Assessment, related_name='topic_post_assessment', **OPTIONAL,on_delete=models.DO_NOTHING)


class TopicSession(BaseContent):
    code = models.CharField(max_length=255, unique=True,**OPTIONAL)
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    description = models.CharField(max_length=500, **OPTIONAL)
    topic = models.ForeignKey(ModuleTopic,on_delete=models.DO_NOTHING)
    pre_assessment = models.ForeignKey(Assessment, related_name='session_pre_assessment', **OPTIONAL,on_delete=models.DO_NOTHING)
    post_assessment = models.ForeignKey(Assessment, related_name='session_post_assessment', **OPTIONAL,on_delete=models.DO_NOTHING)



class Content(BaseContent):
    # CONTENT_TYPE = (
    #     ('PPT', 'PowerPoint'),
    #     ('Video', 'Video'),
    #     ('Docs', 'Document'),
    # )
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=CONTENT_TYPE)
    # version = models.IntegerField(choices= VERSION_TYPE , default= 0 )
    major_version = models.CharField(max_length=50, **OPTIONAL)
    minor_version = models.CharField(max_length=50, **OPTIONAL)
    tags = TaggableManager()
    duration = models.IntegerField()  # Duration in minutes or seconds
    description = models.CharField(max_length=500, **OPTIONAL)
    file = models.FileField(upload_to='content_files/')  # Specify the upload_to path as needed


""" Resource Material Specfic to the Module can be added here such as Resource Material Provided in the session etc"""
class ResourceMaterial(BaseContent):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    content        = models.ForeignKey(Content, on_delete=models.CASCADE)

    def __str__(self):
        return self.content_object


class Mode(BaseContent):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name
    #  MODE_OF_DELIVERY= (
    #     ('PPT', 'PowerPoint Presentation'),
    #     ('Video', 'Video Presentation'),
    #     ('Docs', 'Document'),
    # )
    # short_code = models.CharField(max_length=255)


class SessionType(models.Model):
    # SESSION_TYPE_CHOICES = (
    #     ('Theory', 'Theory'),
    #     ('Practical', 'Practical'),
    # )
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class TeachingAids(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Assest(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


# Template Master
class TrainingMaster(BaseContent):
    code = models.CharField(max_length=255, unique=True, **OPTIONAL)
    description = models.CharField(max_length=255, **OPTIONAL)
    component = models.ForeignKey(Component, on_delete=models.DO_NOTHING, **OPTIONAL)
    module = models.ForeignKey(Module, on_delete=models.DO_NOTHING, **OPTIONAL)
    topic = models.ForeignKey(ModuleTopic, on_delete=models.DO_NOTHING, **OPTIONAL)
    batch = models.ForeignKey(Batch, on_delete=models.DO_NOTHING, **OPTIONAL)
    name = models.CharField(max_length=255)
    duration = models.DurationField(**OPTIONAL)
    type = models.ForeignKey(SessionType, on_delete=models.DO_NOTHING, **OPTIONAL)
    mode = models.ForeignKey(Mode, on_delete=models.DO_NOTHING, **OPTIONAL)
    teaching_aids = models.ManyToManyField(TeachingAids, **OPTIONAL)
    assest = models.ManyToManyField(Assest, **OPTIONAL)
    mm = models.CharField(max_length=100, **OPTIONAL)
    dd = models.CharField(max_length=100, **OPTIONAL)
    pre_assessment = models.ForeignKey(Assessment, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='pre_assessment')
    post_assessment = models.ForeignKey(Assessment, on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='post_assessment')
    content = models.ManyToManyField(Content, **OPTIONAL)



    def __str__(self):
        return self.name


class TrainingDetails(BaseContent):
    # SESSION_TYPE_CHOICES = (
    #     ('Theory', 'Theory'),
    #     ('Practical', 'Practical'),
    # )
    T_STATUS_CHOICES = ((0, 'PENDING'), (1, 'COMPLETED'),)
    training_plan = models.ForeignKey(TrainingMaster, on_delete=models.CASCADE)
    actual_date = models.DateField(**OPTIONAL)
    training_status = models.CharField(max_length=20, choices=T_STATUS_CHOICES, **OPTIONAL)

    # module = models.ForeignKey(Module, on_delete=models.CASCADE)
    # topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    # session = models.ForeignKey(Session, on_delete=models.CASCADE)
    # session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES , **OPTIONAL)
    # session_code = models.CharField(max_length=50 , **OPTIONAL)
    # Month = models.CharField(max_length=20, **OPTIONAL)
    # Day = models.CharField(max_length=20, **OPTIONAL)
    # plan_date = models.DateField(**OPTIONAL)
    # faculty = models.ManyToManyField(User, related_name='faculties')

    def __str__(self):
        return self.training_plan.name


class Program(BaseContent):
    name = models.CharField(max_length=255)
    description = models.CharField(max_length=500, **OPTIONAL)
    
    def __str__(self):
        return self.name

# class ExternalTrainer(BaseContent):
#     et_name = models.CharField(max_length=255)
#     contact_number = models.PositiveIntegerField( **OPTIONAL)
#     cv = models.FileField(upload_to= 'media/ext_trainer_cvs/')
#     topic = models.ManyToManyField(Topic, related_name="ext_trainer_topics")
#     def __str__(self):
#         return self.name
