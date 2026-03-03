from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import LearningVideo

@receiver(post_save, sender=LearningVideo)
def update_user_stats_on_video_save(sender, instance, created, **kwargs):
    """Update user stats when video is saved"""
    if created:
        instance.uploaded_by.videos_uploaded += 1
        instance.uploaded_by.save()

@receiver(post_delete, sender=LearningVideo)
def update_user_stats_on_video_delete(sender, instance, **kwargs):
    """Update user stats when video is deleted"""
    if instance.uploaded_by.videos_uploaded > 0:
        instance.uploaded_by.videos_uploaded -= 1
        instance.uploaded_by.save()