from django.core.management.base import BaseCommand
from node_ratings.models import User

class Command(BaseCommand):
    help = 'Populates the database with some test users and an admin user'

    def handle(self, *args, **options):
        users_data = [
            {'username': 'testuser1', 'email': 'test1@example.com', 'password': 'password123'},
            {'username': 'testuser2', 'email': 'test2@example.com', 'password': 'password456'},
        ]

        admin_data = {'username': 'adminuser', 'email': 'admin@example.com', 'password': 'adminpassword', 'is_staff': True, 'is_superuser': True}

        self.stdout.write(self.style.SUCCESS('Starting to populate users...'))

        # Create regular users
        for user_info in users_data:
            user, created = User.objects.get_or_create(username=user_info['username'], defaults={'email': user_info['email']})
            if created:
                user.set_password(user_info['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Created user: {user.username}'))
            else:
                self.stdout.write(self.style.WARNING(f'User already exists: {user.username}'))

        # Create admin user
        admin, created = User.objects.get_or_create(username=admin_data['username'], defaults={'email': admin_data['email'], 'is_staff': admin_data['is_staff'], 'is_superuser': admin_data['is_superuser']})
        if created:
            admin.set_password(admin_data['password'])
            admin.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: {admin.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'Admin user already exists: {admin.username}'))

        self.stdout.write(self.style.SUCCESS('Successfully populated users.'))
