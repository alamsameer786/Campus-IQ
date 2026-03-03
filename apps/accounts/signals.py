from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import UserActivity

User = get_user_model()

@receiver(post_save, sender=User)
def create_activity_on_user_creation(sender, instance, created, **kwargs):
    """Create activity when user is created"""
    if created:
        UserActivity.objects.create(
            user=instance,
            activity_type='account_creation',
            description=f'User account created for {instance.email}'
        )