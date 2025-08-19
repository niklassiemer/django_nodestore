# your_app_name/forms.py
from django import forms
from .models import RepoSuggestion, SuggestedTag
from taggit.forms import TagField

class SuggestionForm(forms.ModelForm):
    tags = TagField(required=False, help_text="Enter tags separated by commas")

    class Meta:
        model = RepoSuggestion
        fields = ['repo_name', 'repo_url', 'pypi_name', 'conda_forge_name', 'tags']

class SuggestTagForm(forms.Form):
    tag_name = forms.CharField(max_length=100, label="Suggest a Tag")
