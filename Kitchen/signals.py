from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User, Group
from .models import Chef

@receiver(post_save, sender=Chef)
def add_chef_to_group(sender, instance, created, **kwargs):
    """Add newly created chef to 'Chef' group"""
    if created:
        try:
            chef_group, _ = Group.objects.get_or_create(name='Chef')
            instance.user.groups.add(chef_group)
        except Exception as e:
            print(f"Error adding user to Chef group: {e}")
