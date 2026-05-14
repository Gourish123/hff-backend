from django.db import models
from masterdata.models import BaseContent , Boundary
from django.contrib.auth.models import User , Group
from constants import OPTIONAL
from django.core.exceptions import ValidationError
from masterdata.models import MasterLookUp
# Create your models here.


class Component(BaseContent):
    name = models.CharField(max_length=255 )
    descriptions = models.CharField(max_length=500 , **OPTIONAL )
    trainee_type = models.ForeignKey(MasterLookUp ,related_name="trainee_type",on_delete=models.DO_NOTHING ,**OPTIONAL )
    def __str__(self):
        return self.name

class Donor(BaseContent):
    name = models.CharField(max_length=255)
    contact_no = models.CharField(**OPTIONAL)
    contact_no2 = models.CharField(**OPTIONAL)
    contact_person_name = models.CharField(max_length=255, null= True , blank= True )
    email = models.CharField(max_length=255 , **OPTIONAL)

class Project(BaseContent):
    name = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField()
    component = models.ManyToManyField(Component, related_name="project_component", blank=True, null=True)
    boundary = models.ManyToManyField(Boundary) # not going to use : review required 21-08-24
    donor = models.ManyToManyField(Donor , **OPTIONAL)
    pm = models.ManyToManyField(User, related_name='pm_projects', limit_choices_to={'groups__name': 'PM'} , **OPTIONAL) # Note : By default all the pm will mapped with all projects so i use signals for this feature
    # apm = models.ManyToManyField(User, related_name='apm_projects', limit_choices_to={'groups__name': 'APM'}, through='ProjectAPM', through_fields=('project', 'apm'))
    # apm = models.ManyToManyField(User, related_name='apm_projects', limit_choices_to={'groups__name': 'APM'})
    apm = models.ManyToManyField(User,related_name="apm_projects" ,limit_choices_to={'groups__name': 'APM'} ,**OPTIONAL) # As apm can assign for multiple project aslo so Removing , Unique Constant
    spoc = models.ForeignKey(User, related_name='spoc_projects', limit_choices_to={'groups__name': 'SPOC'}, on_delete=models.SET_NULL, null=True, blank=True)  # Single select for SPOC, allow null
    impact_team = models.ManyToManyField(User, related_name='impact_team_projects', limit_choices_to={'groups__name': 'Impact Team'}, blank=True)  # Multi-select for Impact Team
    partnership_team = models.ManyToManyField(User, related_name='partnership_team_projects',  limit_choices_to={'groups__name': 'Partnership Team'}, blank=True)  # Multi-select for Partnership Team
    descriptions = models.CharField(max_length=500 ,**OPTIONAL )
    reporting_frequency = models.IntegerField(blank=True,null=True,choices=((1, 'Monthly'), (2, 'Quarterly'), (3, 'Half yearly'), (4, 'Annual'))) # need review
    # 1. Monthly 2. Quarterly 3. Half yearly 4. Annual
    # beneficiary = models.ManyToManyField(Group  ) # remove : review required 21-08-24
    staff_count = models.IntegerField(**OPTIONAL)
    project_status = models.IntegerField(blank=True,null=True,choices=((1, 'Yet to start'), (2, 'ongoing'), (3, 'completed')))
    status = models.CharField(max_length=50, default='ongoing')
    # Recipient in Wireframe: CHE,SHE
    # class Meta:
    #         constraints = [
    #             models.UniqueConstraint(fields=['name', 'apm'], name='unique_project_apm')
    #         ]

    def __str__(self):
        return self.name

# class ProjectAPM(BaseContent):
#     project = models.ForeignKey(Project, on_delete=models.CASCADE)
#     apm = models.ForeignKey(User, related_name='project_apms', on_delete=models.DO_NOTHING, limit_choices_to={'groups__name': 'APM'})

    # class Meta:
    #     constraints = [
    #         models.UniqueConstraint(fields=['project', 'apm'], name='unique_project_apm')
    #     ]

    # def save(self, *args, **kwargs):
    #     if ProjectAPM.objects.filter(project=self.project, apm=self.apm).exists():
    #         raise ValidationError(f'The combination of {self.project} and {self.apm} already exists.')
    #     super().save(*args, **kwargs)