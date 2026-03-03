from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import ProblemAttempt

@receiver(post_save, sender=ProblemAttempt)
def update_progress_on_attempt(sender, instance, created, **kwargs):
    """Update user progress when problem is attempted"""
    if not created and instance.status == 'solved':
        # Update UserProgress for each topic related to the problem
        for topic in instance.problem.topics.all():
            progress, _ = instance.user.dsa_progress.get_or_create(
                topic=topic,
                defaults={'status': 'in_progress'}
            )
            
            progress.problems_attempted += 1
            progress.problems_solved += 1
            
            if progress.problems_solved >= 3 and progress.status != 'completed':
                progress.status = 'completed'
                progress.completed_at = instance.completed_at
            
            progress.save()