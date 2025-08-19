from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.shortcuts import redirect
from django.urls import path
from .models import User, Repo, Rate, Comment, RepoSuggestion, SuggestedTag
from taggit.models import Tag
from taggit.forms import TagField  # Import TagField

class RepoAdmin(admin.ModelAdmin):
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        form.base_fields['tags'].required = False
        return form

admin.site.register(User, UserAdmin)
admin.site.register(Repo)#, RepoAdmin)
admin.site.register(Rate)
admin.site.register(Comment)

class SuggestionAdmin(admin.ModelAdmin):
    list_display = ('repo_name', 'submitted_at', 'suggested_by', 'status')
    list_filter = ('status',)
    actions = ['approve_suggestion', 'reject_suggestion']
    change_form_template = 'node_ratings/admin/suggestion_change_form.html'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('suggestion/<int:suggestion_id>/approve/', self.admin_site.admin_view(self.approve_view), name='approve_suggestion_view'),
        ]
        return custom_urls + urls

    def approve_suggestion(self, request, queryset):
        for suggestion in queryset:
            if suggestion.status == 'pending':
                repo = Repo.objects.create(
                    repo_name=suggestion.repo_name,
                    repo_url=suggestion.repo_url,
                    pypi_name=suggestion.pypi_name,
                    conda_forge_name=suggestion.conda_forge_name,
                )
                repo.tags.add(*suggestion.tags.names())
                suggestion.status = 'approved'
                suggestion.save()
        self.message_user(request, f'{queryset.count()} suggestion(s) approved and added as repos.')
    approve_suggestion.short_description = "Approve selected suggestions and add to repos"

    def reject_suggestion(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f'{queryset.count()} suggestion(s) rejected.')
    reject_suggestion.short_description = "Reject selected suggestions"

    def approve_view(self, request, suggestion_id):
        suggestion = self.get_object(request, suggestion_id)
        if suggestion.status == 'pending':
            repo = Repo.objects.create(
                repo_name=suggestion.repo_name,
                repo_url=suggestion.repo_url,
                pypi_name=suggestion.pypi_name,
                conda_forge_name=suggestion.conda_forge_name,
            )
            repo.tags.add(*suggestion.tags.names())
            suggestion.status = 'approved'
            suggestion.save()
            self.message_user(request, f'Suggestion "{suggestion.repo_name}" approved and added as a repo.')
            return redirect('admin:node_ratings_suggestion_changelist')
        else:
            self.message_user(request, f'Suggestion "{suggestion.repo_name}" is not pending approval.', level='ERROR')
            return redirect('admin:node_rating_suggestion_change', suggestion.pk)

admin.site.register(RepoSuggestion, SuggestionAdmin)

class SuggestedTagAdmin(admin.ModelAdmin):
    list_display = ('tag_name', 'repo', 'submitted_at', 'suggested_by', 'status')
    list_filter = ('status', 'repo')
    actions = ['approve_suggested_tag', 'reject_suggested_tag']

    def approve_suggested_tag(self, request, queryset):
        for suggested_tag in queryset:
            if suggested_tag.status == 'pending':
                repo = suggested_tag.repo
                repo.tags.add(suggested_tag.tag_name)
                suggested_tag.status = 'approved'
                suggested_tag.save()
                self.message_user(request, f'Tag(s) approved and added to the respective repos.')
            elif suggested_tag.status != 'pending':
                self.message_user(request, f'Tag "{suggested_tag.tag_name}" for {suggested_tag.repo.repo_name} is not pending.', level='WARNING')
    approve_suggested_tag.short_description = "Approve selected suggested tags and add to repos"

    def reject_suggested_tag(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f'{queryset.count()} suggested tag(s) rejected.')
    reject_suggested_tag.short_description = "Reject selected suggested tags"

admin.site.register(SuggestedTag, SuggestedTagAdmin)
