from django.db import models

from django.contrib.auth.models import AbstractUser
from taggit.managers import TaggableManager


class User(AbstractUser):
    pass

# Create your models here.

class Repo(models.Model):
    repo_name = models.CharField(max_length=100)
    repo_url = models.URLField(max_length=300)
    pypi_name = models.CharField(max_length=100,blank=True,)
    conda_forge_name = models.CharField(max_length=100,blank=True,)
    tags = TaggableManager(blank=True) # Add this line

    def __str__(self):
        return self.repo_name


class Rate(models.Model):
    repo = models.ForeignKey(Repo, on_delete=models.CASCADE)
    user =  models.ForeignKey(User, on_delete=models.CASCADE)
    rate = models.IntegerField(blank=True)

class Comment(models.Model):
    repo = models.ForeignKey(Repo, on_delete=models.CASCADE)
    user =  models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()

class Suggestion(models.Model):
     STATUS_CHOICES = [
         ('pending', 'Pending Approval'),
         ('approved', 'Approved'),
         ('rejected', 'Rejected'),
     ]
     repo_name = models.CharField(max_length=100)
     repo_url = models.URLField(max_length=300)
     pypi_name = models.CharField(max_length=100, blank=True)
     conda_forge_name = models.CharField(max_length=100, blank=True)
     tags = TaggableManager(blank=True) # Tags are optional for suggestions
     suggested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
     submitted_at = models.DateTimeField(auto_now_add=True)
     status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

     def __str__(self):
         return f"Suggestion: {self.repo_name} ({self.status})"

class SuggestedTag(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    repo = models.ForeignKey(Repo, on_delete=models.CASCADE)
    tag_name = models.CharField(max_length=100)
    suggested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Suggestion: '{self.tag_name}' for {self.repo.repo_name} ({self.status})"
