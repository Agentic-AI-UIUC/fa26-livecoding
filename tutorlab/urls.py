from django.urls import path

from progress import views

urlpatterns = [
    path("", views.learner_index, name="learner_index"),
    path("learner/", views.learner_detail, name="learner_detail"),
    path("learner/timeline/", views.learner_timeline, name="learner_timeline"),
]
