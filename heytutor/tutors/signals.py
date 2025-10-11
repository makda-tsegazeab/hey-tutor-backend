from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import TutorProfile

# @receiver(post_save, sender=User)
# def create_profile(sender, instance, created, **kwargs):
#     if created:
#         TutorProfile.objects.create(user=instance)

@receiver(post_delete, sender=TutorProfile)
def delete_user(sender, instance, **kwargs):
    instance.user.delete()