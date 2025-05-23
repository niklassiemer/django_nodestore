
from django.urls import path

from . import views

urlpatterns = [
    path('', views.repo_list, name='repo_list'), # The overview page, at the root of your app's URLs
    path('repo/<int:repo_id>/rate/', views.rate_repo, name='rate_repo'),
    path('tag/<slug:tag_slug>/', views.repo_list, name='repo_list_by_tag'), # Filter by tag
    path('suggest/', views.suggest_repo, name='suggest_repo'), # Add this line
    path('repo/<int:repo_id>/suggest_tag/', views.suggest_tag, name='suggest_tag'), # Add this line
]
