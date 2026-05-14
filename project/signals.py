from django.dispatch import receiver
from django.db.models.signals import post_save
from django.contrib.auth.models import User
from .models import Project


# To assign (by default) all PM to Projects
@receiver(post_save, sender=Project)
def assign_pm_to_project(sender, instance, created, **kwargs):
    if created:
        # Get all users with the 'PM' role
        pm_users = User.objects.filter(groups__name='PM')
        # Assign all 'PM' users to the new project
        instance.pm.add(*pm_users)