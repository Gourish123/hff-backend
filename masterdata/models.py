from django.db import models
from constants import OPTIONAL
from simple_history.models import HistoricalRecords
from choices import *
from django.contrib.auth.models import User


class BaseContent(models.Model):
    ACTIVE_CHOICES = ((0, 'Inactive'), (2, 'Active'), (1, 'Migrated'), (3, "Archived"))
    active = models.PositiveIntegerField(choices=ACTIVE_CHOICES,
                                         default=2)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    modified_by = models.ForeignKey(User,on_delete=models.DO_NOTHING,**OPTIONAL)
    history = HistoricalRecords(inherit=True)

    class Meta:
        # -----------------------------------------#
        # Don't create a table in database
        # This table is abstract
        # --------------------ends here--------------------#
        abstract = True

class BoundaryLevel(BaseContent):
    name = models.CharField('Name', max_length=100)
    code = models.PositiveIntegerField(**OPTIONAL)
    parent = models.ForeignKey('self', on_delete=models.DO_NOTHING,**OPTIONAL)

    def __str__(self):
        """Return Name."""
        return str(self.name)

class Boundary(BaseContent):
    # Boundary Level
    # 1 = State , 2 = District etc
    """Table to Save DIfferent Locations based on Level."""
    region = models.IntegerField(choices=REGION_CHOICES,**OPTIONAL)
    name = models.CharField('Name', max_length=100)
    code = models.CharField('Location Code', max_length= 20)
    boundary_level = models.ForeignKey('BoundaryLevel',on_delete= models.DO_NOTHING,)
    parent = models.ForeignKey('self',on_delete=models.DO_NOTHING, **OPTIONAL)
    location_type  = models.IntegerField(choices=LOCATION_TYPE,**OPTIONAL)
    temp_id = models.PositiveIntegerField(**OPTIONAL)
    latitude = models.CharField(max_length=50 , **OPTIONAL)
    longitude = models.CharField(max_length=50 , **OPTIONAL)
    demo_scale = models.IntegerField(choices=DEMO_SCALE,**OPTIONAL)
    special_project = models.IntegerField(choices=YES_NO,**OPTIONAL)
    state_level = models.IntegerField(choices=YES_NO,**OPTIONAL)


    def __str__(self):
        """Return Name."""
        return f' {self.name} - {self.id} - level:{self.boundary_level.id}' 
    
# For Store Master Look up data
class MasterLookUp(BaseContent):
    name = models.CharField(max_length=50)
    parent = models.ForeignKey('self', **OPTIONAL,on_delete=models.DO_NOTHING)
    slug = models.SlugField(("Slug"), unique=True)
    order = models.IntegerField(default=0)
    def __str__(self):
        return str(self.id)+"--"+str(self.name) + "--"+ str(self.slug)