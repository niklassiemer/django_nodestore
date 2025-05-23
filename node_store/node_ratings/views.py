from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from taggit.models import Tag
from .models import Repo, Rate, Comment, SuggestedTag
from django.contrib import messages
from .forms import SuggestionForm, SuggestTagForm


def suggest_repo(request):
    if request.method == 'POST':
        form = SuggestionForm(request.POST)
        if form.is_valid():
            suggestion = form.save(commit=False)
            suggestion.suggested_by = request.user if request.user.is_authenticated else None
            suggestion.save()
            form.save_m2m() # Save the tags
            messages.success(request, 'Your repository suggestion has been submitted and is pending approval.')
            return redirect('repo_list') # Redirect to the repo list page after submission
        else:
            messages.error(request, 'There was an error in your submission. Please correct the fields below.')
    else:
        form = SuggestionForm()

    return render(request, 'node_ratings/suggest_repo.html', {'form': form})

def repo_list(request, tag_slug=None):
    """
    Displays a list of repositories, optionally filtered by a tag.
    """
    repos = Repo.objects.annotate(avg_rate=Avg('rate__rate'))
    selected_tag = None
    if tag_slug:
        selected_tag = get_object_or_404(Tag, slug=tag_slug)
        repos = repos.filter(tags=selected_tag)

    tags = Tag.objects.all()
    context = {'repos': repos, 'tags': tags, 'selected_tag': selected_tag}
    return render(request, 'node_ratings/repo_list.html', context)


@login_required
def rate_repo(request, repo_id):
    """
    Handles displaying the rating form and processing rating submissions for a specific repository.
    """
    repo = get_object_or_404(Repo, id=repo_id)
    user = request.user

    # Try to get the existing rate for this user and repo
    existing_rate = Rate.objects.filter(repo=repo, user=user).first()

    if request.method == 'POST':
        # Process the submitted rating
        try:
            submitted_rate_value = int(request.POST.get('rate'))
            if not (1 <= submitted_rate_value <= 5): # Example: ratings from 1 to 5
                raise ValueError("Rating must be between 1 and 5.")

            if existing_rate:
                # Update existing rate
                existing_rate.rate = submitted_rate_value
                existing_rate.save()
                message = "Your rating has been updated successfully!"
            else:
                # Create new rate
                Rate.objects.create(repo=repo, user=user, rate=submitted_rate_value)
                message = "Thank you for your rating!"

            # You can redirect to a success page, the repo detail page, or stay on the same page
            # For simplicity, let's redirect back to the same page with a success message
            return redirect('repo_list')

        except (ValueError, TypeError):
            message = "Invalid rating. Please enter a number between 1 and 5."
        except Exception as e:
            message = f"An error occurred: {e}"

    else:
        # For GET request, prepare the context for rendering the form
        message = None # No message on initial load

    context = {
        'repo': repo,
        'existing_rate': existing_rate,
        'message': message,
        'rating_options': range(1, 6) # Example: [1, 2, 3, 4, 5]
    }
    return render(request, 'node_ratings/rate_repo.html', context)

@login_required
def suggest_tag(request, repo_id):
    repo = get_object_or_404(Repo, id=repo_id)
    existing_tags = Tag.objects.all().order_by('name') # Fetch all existing tags

    if request.method == 'POST':
        form = SuggestTagForm(request.POST)
        if form.is_valid():
            suggested_tag = SuggestedTag(
                repo=repo,
                tag_name=form.cleaned_data['tag_name'],
                suggested_by=request.user if request.user.is_authenticated else None
            )
            suggested_tag.save()
            messages.success(request, f'Your tag suggestion "{suggested_tag.tag_name}" for {repo.repo_name} has been submitted for approval.')
            return redirect('repo_list') # Or perhaps a detail page for the repo
        else:
            messages.error(request, 'There was an error in your tag suggestion.')
    else:
        form = SuggestTagForm()

    return render(request, 'node_ratings/suggest_tag_form.html', {'form': form, 'repo': repo, 'existing_tags': existing_tags})
