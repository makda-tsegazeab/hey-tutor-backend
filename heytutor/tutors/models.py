from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
import os

class TutorProfile(models.Model):
    SEX_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    ID_TYPE_CHOICES = [
        ('NATIONAL_ID', 'National ID'),
        ('KEBELLE_ID', 'Kebelle ID'),
        ('PASSPORT', 'Passport'),
        ('SCHOOL_ID', 'School ID'),
    ]
    GRADE_CHOICES = [
        ('KG', 'Kindergarten'),
        ('1-4', 'Grades 1-4'),
        ('5-6', 'Grades 5-6'),
        ('7-8', 'Grades 7-8'),
        ('9-10', 'Grades 9-10'),
        ('11-12', 'Grades 11-12'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField(
        null=False, blank=False,
        validators=[MinValueValidator(1), MaxValueValidator(150)]
    )
    sex = models.CharField(max_length=1, choices=SEX_CHOICES, null=False, blank=False)
    grades_taught = models.CharField(max_length=20, choices=GRADE_CHOICES, null=True, blank=True)
    subjects = models.CharField(max_length=500, null=True, blank=True)
    phone_number = models.CharField(
        max_length=20, null=False, blank=False,
        validators=[RegexValidator(
            regex=r'^\+251[0-9]{9}$',
            message='Phone number must be in the format +251xxxxxxxxx (12 digits).'
        )]
    )
    alternative_phone_number = models.CharField(
        max_length=20, null=True, blank=True,
        validators=[RegexValidator(
            regex=r'^\+251[0-9]{9}$',
            message='Alternative phone number must be in the format +251xxxxxxxxx (12 digits).'
        )]
    )
    min_price_per_hour = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0.01)]
    )
    city_or_town = models.CharField(max_length=100, null=True, blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    id_type = models.CharField(max_length=20, choices=ID_TYPE_CHOICES, null=True, blank=True)
    id_image_front = models.ImageField(upload_to='id_images/front/', null=True, blank=True)
    id_image_back = models.ImageField(upload_to='id_images/back/', null=True, blank=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Handle image updates/deletion for profile_pic
        if self.pk:
            old_instance = TutorProfile.objects.get(pk=self.pk)
            if old_instance.profile_pic and old_instance.profile_pic != self.profile_pic:
                if os.path.isfile(old_instance.profile_pic.path):
                    os.remove(old_instance.profile_pic.path)
        elif not self.profile_pic:
            self.profile_pic = None

        # Handle id_image_front
        if self.pk:
            old_instance = TutorProfile.objects.get(pk=self.pk)
            if old_instance.id_image_front and old_instance.id_image_front != self.id_image_front:
                if os.path.isfile(old_instance.id_image_front.path):
                    os.remove(old_instance.id_image_front.path)
        elif not self.id_image_front:
            self.id_image_front = None

        # Handle id_image_back
        if self.pk:
            old_instance = TutorProfile.objects.get(pk=self.pk)
            if old_instance.id_image_back and old_instance.id_image_back != self.id_image_back:
                if os.path.isfile(old_instance.id_image_back.path):
                    os.remove(old_instance.id_image_back.path)
        elif not self.id_image_back:
            self.id_image_back = None

        super().save(*args, **kwargs)