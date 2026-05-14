from django.db import models
from masterdata.models import BaseContent , Boundary , BoundaryLevel
from django.contrib.auth.models import User
from constants import OPTIONAL
from django.contrib.auth.models import Group
from import_export import resources
# from program.models import Partner
from choices import *
from django_ckeditor_5.fields import CKEditor5Field
from lms.models import Program
from django.utils import timezone
from datetime import timedelta

class UserLocationMapping(BaseContent):
  user = models.ForeignKey(User,related_name = "user" , on_delete=models.CASCADE)
  boundary = models.ForeignKey(Boundary, on_delete=models.DO_NOTHING) 

  def __str__(self):
        # sets name as unicode
        return  "%s---(%s)" % (self.user, self.boundary)


class OrganizationUnit(BaseContent):
    ORGANIZATION_TYPE_CHOCES = ((1, 'Non-Location'), (2, 'Location'),)
    ORGANIZATION_LEVEL_CHOCES = ( (1, 'State'), (2, 'District'), (3, 'Block'), )

    name = models.CharField(max_length=150, null=True, blank=True)
    organization_type = models.IntegerField(choices=ORGANIZATION_TYPE_CHOCES, default=1)
    organization_level = models.IntegerField(choices=ORGANIZATION_LEVEL_CHOCES,  null=True, blank=True)
    slug = models.SlugField("SEO friendly url, use only aplhabets and hyphen", max_length=60, null=True, blank=True)
    parent = models.ForeignKey('self', **OPTIONAL,on_delete=models.DO_NOTHING)
    order = models.IntegerField(null=True, blank=True)
    group = models.ManyToManyField(Group,)

    def __str__(self):
        if self.parent:
            return "%s - %s" % (self.name, self.parent.name)
        else:
            return str(self.name)


   
# Extendend User profile : To store user profile information  
class UserProfile(BaseContent):
    user = models.OneToOneField(User,related_name = "user_profile" , on_delete=models.CASCADE)
    che_id = models.CharField(unique=True , **OPTIONAL)
    organization_unit = models.ForeignKey(OrganizationUnit, **OPTIONAL, on_delete=models.DO_NOTHING)  
    ie_access = models.IntegerField(choices=IE_CHOICES,**OPTIONAL)
    user_loc = models.ForeignKey(Boundary, on_delete=models.DO_NOTHING , **OPTIONAL) # user's address
    contact_number = models.CharField(max_length=50, **OPTIONAL)
    tot_exm_passed = models.PositiveIntegerField(choices=TOT_XM_PASSED, default=2)
    def __str__(self):
            # sets name as unicode
            return  "%s" % (self.user)

# # Cutomize  django group table and add import_export fun
# class GroupResource(resources.ModelResource):
#     class Meta:
#         model = Group
#         fields = '__all__'

# Extended auth.Group table : For mapping with program
class GroupProfile(BaseContent):
    group = models.OneToOneField('auth.Group', on_delete=models.CASCADE)
    role_code = models.CharField(max_length=50, unique=True)
    program   =  models.ManyToManyField(Program , **OPTIONAL)
    access_type  = models.PositiveIntegerField(choices = INTERFACE_CHOICE,default=1)
    login_type   = models.PositiveIntegerField(choices = LOGIN_TYPE,default=1)


    def __str__(self):
        return f'{self.group.name} -- {self.program.name}'


class Menus(BaseContent):
    #-------------------#
    # Menus module
    # parent is a foriegn key
    # slug field is used
    #--------------------#
    name = models.CharField(max_length=100)
    slug = models.SlugField(
        "SEO friendly url, use only aplhabets and hyphen", max_length=60,unique=True)
    parent = models.ForeignKey('self',on_delete=models.DO_NOTHING, related_name= 'children',blank=True, null=True)
    front_link = models.CharField(max_length=512, blank=True)
    backend_link = models.CharField(max_length=512, blank=True)
    icon = models.CharField(max_length=512, blank=True)
    order = models.IntegerField(null=True, blank=True)
    inner_display = models.BooleanField(default=False)

    class Meta:
        ordering = ('order',)
        verbose_name_plural = 'Menus'

    def __str__(self):
        # string method to return name
        # hairarchy_name = self.name
        # if self.parent:
        #     hairarchy_name = hairarchy_name +'--'+ self.parent.name
        #     if self.parent.parent:
        #         hairarchy_name = hairarchy_name +'--'+ self.parent.parent.name
        return str(self.name)
    
    def get_sub_menus(self,params):
        menu = []
        columns = params.get('columns',[])
        per = params.get('per',[])
        menu_ids = params.get('menu_ids',[])
        sub_menu = Menus.objects.filter(id__in=menu_ids,parent=self,active=2).order_by('order')
        for i in sub_menu:
            dict = {}
            [dict.update({attr:getattr(i,attr)}) for attr in columns]
            dict.update({"perm":per.get(i.slug)})
            dict.update({"child_menu":i.get_sub_menus({'per':per,"columns": columns,'menu_ids':menu_ids})})
            menu.append(dict)
        return menu

class RoleConfig(BaseContent):
    #-----------------------#
    # role config model
    # role,menu is a foriegn key
    #------------------------#
    group = models.ForeignKey(Group,on_delete=models.DO_NOTHING, blank=True, null=True)
    menu = models.ForeignKey(Menus,on_delete=models.DO_NOTHING , related_name='role_configs')
    add = models.BooleanField(default=False)
    edit = models.BooleanField(default=False)
    view = models.BooleanField(default=False)
    delete = models.BooleanField(default=False)
    search = models.BooleanField(default=False)
    dashboard_display = models.PositiveIntegerField(default=0)

    def __str__(self):
        return str(self.menu)

    class Meta:
        verbose_name_plural = 'Role Config'
        unique_together = [('menu','group')]


# To capture device details
class UserDeviceDetails(BaseContent):
    user = models.ForeignKey(User,related_name="device_details_user", on_delete=models.DO_NOTHING)
    version_code = models.CharField(max_length=10, blank=True, null=True)
    app_version = models.CharField(max_length=10, blank=True, null=True)
    imei = models.CharField(max_length=100, blank=True, null=True)
    osversion = models.CharField(max_length=255, blank=True, null=True)
    modelname = models.CharField(max_length=255, blank=True, null=True)
    ps  = models.CharField('Primary Space',max_length=255, blank=True, null=True)
    ss  = models.CharField('Secondary Space',max_length=255, blank=True, null=True)
    freespace = models.CharField(max_length=255, blank=True, null=True)
    app_size  = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        # unicode for DetailedUserSurveyMap
        return str(self.user)

# To store device login activity 
class UserLoginLogoutActivity(BaseContent):
    user = models.ForeignKey(User,related_name="login_user" ,on_delete=models.DO_NOTHING)
    activity =  models.PositiveIntegerField(choices=((2,'LOGIN'),(0,'LOGOUT')))
    modelname = models.CharField(max_length=255, blank=True, null=True)
    act_time = models.DateTimeField()

    def __str__(self):
        # unicode for DetailedUserSurveyMap
        return str(self.user)

# #  Version update release note
# class VersionUpdate(BaseContent):
#     version_code = models.IntegerField(default=0)
#     version_name = models.CharField(max_length=100, blank=True, null=True)
#     force_update = models.BooleanField(default=True)
#     date = models.DateTimeField(auto_now=True)
#     interface  = models.PositiveIntegerField(choices=INTERFACE_CHOICE,default=3)
#     # releasenotes  = RichTextField(blank=True,null=True)
#     releasenotes=CKEditor5Field('Text', config_name='extends')
#     release_date  = models.DateField(blank=True,null=True)

#     def __str__(self):
#         return str(self.version_code)

class OTP(models.Model):
    mobile_number = models.CharField(max_length=15, unique=True)
    otp_code = models.CharField(max_length=6)
    verified  = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return str(self.mobile_number)

    def is_valid(self):
        return self.created_at >= timezone.now() - timedelta(minutes=5) and not self.verified

class StaffGoogleEmail(BaseContent):
    email = models.EmailField(unique=True)
    roles = models.ForeignKey(Group,on_delete=models.DO_NOTHING)


    def __str__(self):
        return self.email