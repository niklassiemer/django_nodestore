from django.core.management.base import BaseCommand
from node_ratings.models import Repo
from taggit.models import Tag
import requests
import json
import os


GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
ORG = "pyiron-node-store"


def get_repos(org):
    headers = {}
    if GITHUB_TOKEN:
        headers['Authorization'] = f'Bearer {GITHUB_TOKEN}'
    url = f"https://api.github.com/orgs/{org}/repos"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()


def get_custom_properties(repo_url):
    headers = {}
    if GITHUB_TOKEN:
        headers['Authorization'] = f'Bearer {GITHUB_TOKEN}'
    custom_properties_url = f"{repo_url}/properties/values"
    try:
        response = requests.get(custom_properties_url, headers=headers)
        response.raise_for_status()
        properties = {}
        for prop in response.json():
            properties[prop["property_name"]] = prop["value"]
        return properties
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return {} # Keine Custom Properties gefunden
        else:
            print(f"Fehler beim Abrufen der Custom Properties für {repo_url}: {e}")
            return None


class Command(BaseCommand):
    help = 'Populates the database with some initial repositories'

    def handle(self, *args, **options):
        repos_data = []
        for repo in get_repos(ORG):
            tags = []
            custom_props = get_custom_properties(repo["url"])
            print(custom_props)
            if custom_props['pyiron_node_store_infrastructure_repo'] == 'true':
                continue
            elif  custom_props['pyiron_workflow_node'] == 'true':
                tags = ['pyiron_workflow_node']
            repos_data.append({
                "repo_name": repo["name"],
                "repo_url": repo["html_url"],
                "tags": tags
                })

        self.stdout.write(self.style.SUCCESS('Starting to populate repositories...'))

        for repo_info in repos_data:
            repo, created = Repo.objects.get_or_create(
                repo_url=repo_info['repo_url'],
                defaults={
                    'repo_name': repo_info.get('repo_name', ''),
                    'pypi_name': repo_info.get('pypi_name', ''),
                    'conda_forge_name': repo_info.get('conda_forge_name', ''),
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created repo: {repo.repo_name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Repo already exists: {repo.repo_name}'))

            # Add tags
            if 'tags' in repo_info:
                for tag_name in repo_info['tags']:
                    tag, created = Tag.objects.get_or_create(name=tag_name)
                    repo.tags.add(tag)
                self.stdout.write(self.style.SUCCESS(f'  Added tags: {", ".join(repo_info["tags"])}'))

        self.stdout.write(self.style.SUCCESS('Successfully populated repositories.'))
