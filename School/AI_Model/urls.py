from django.urls import path
from .views import UploadLessonView
from .views import generate_mcq

urlpatterns = [
    path('upload-lesson/', UploadLessonView.as_view()),
    path('generate-mcq/',generate_mcq,name='generate_mcq' )
]