from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Note

@receiver(post_save, sender=Note)
def update_user_stats_on_note_save(sender, instance, created, **kwargs):
    """Update user stats when note is saved"""
    if created:
        instance.uploaded_by.notes_uploaded += 1
        instance.uploaded_by.save()

@receiver(post_delete, sender=Note)
def update_user_stats_on_note_delete(sender, instance, **kwargs):
    """Update user stats when note is deleted"""
    if instance.uploaded_by.notes_uploaded > 0:
        instance.uploaded_by.notes_uploaded -= 1
        instance.uploaded_by.save()