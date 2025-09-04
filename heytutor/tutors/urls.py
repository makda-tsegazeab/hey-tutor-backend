from django.urls import path
from .views import TutorProfileList, TutorProfileDetail, ContactTutor

app_name = 'tutors'

urlpatterns = [
    path('', TutorProfileList.as_view(), name='tutor-list'),
    path('<int:pk>/', TutorProfileDetail.as_view(), name='tutor-detail'),
    path('contact/', ContactTutor.as_view(), name='contact-tutor'),
]