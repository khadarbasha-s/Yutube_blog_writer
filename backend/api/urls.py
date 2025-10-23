from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

app_name = 'api'  # Add this line for URL namespacing

urlpatterns = [
    path('search/', views.search, name='search'),
    path('video/', views.serve_video, name='serve_video'),
]