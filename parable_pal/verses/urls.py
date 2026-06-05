from django.urls import path
from . import views

urlpatterns = [
    path('', views.index),
    path('verses/get_verses', views.get_verses),
    path('verses/get_verse_info', views.get_verse_info),
    path('verses/get_full_chapter', views.get_full_chapter),
]
