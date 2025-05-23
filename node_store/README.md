# node_store UI via Django

How to set up a dev verion:
- clone the repo
- Create a conda environment from the environment.yml and switch to that environment
- go into node_store: `cd node_store`
- run `python manage.py makemigrations node_ratings`
- run `python manage.py migrate`
- run `python manage.py populate_repos`
- run `python manage.py populate_users`
- start the server with `python manage.py runserver`

Now you can access the Application at `http://127.0.0.1:8000/node_ratings/` and the admin interface at `http://127.0.0.1:8000/admin/`.

You have 3 users availble at this stage:
- testuser1 with password123
- testuser2 with password456
- adminuser with adminpassword
