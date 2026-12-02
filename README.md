# Campus Connect

**Club Membership and Activity Management System** built with Django.

Campus Connect centralises college club administration: students can explore clubs, apply for membership, register for activities, read announcements and download documents, while admins manage everything from one dashboard.

## Features

### Admin
- Dashboard with visit tracking (sessions) and previous-visit time (cookies)
- Add, edit and delete clubs and activities
- Review membership requests (view the student's reason) and approve or reject them
- View activity registrations and filter them by club
- Publish announcements
- Upload, view and delete documents
- Django's built-in admin interface for user management

### Student
- Sign up, log in and log out
- Dashboard with club and activity information
- Browse clubs and apply for membership (reason + agreement to rules)
- Check membership status and re-apply after a rejection
- Register for / cancel activities (only for clubs where membership is approved), using the Fetch API
- View announcements and download documents
- Upload or delete a profile picture (a default image is used otherwise)

## Tech Stack
- **Backend:** Python, Django 5.2, Django ORM, SQLite
- **Frontend:** HTML, CSS, JavaScript (Fetch API), Django Template Language
- **Other:** Django authentication and groups, ModelForms, sessions, cookies, file uploads, CSRF protection

## Project Structure
```
djangosite/          Project settings and URL routing
clubmembership/      Main app: models, views, forms, templates, static files, migrations
media/               Uploaded documents and profile images
db.sqlite3           SQLite database
manage.py            Django management utility
```

## Database Models
`Club`, `Activity`, `Membership`, `ActivityRegistration`, `Announcement`, `Document`, `Profile`

## How to Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/Vaish-naviG/Campus-Connect.git
   cd Campus-Connect
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set the secret key** (the project reads it from an environment variable)
   ```powershell
   $env:DJANGO_SECRET_KEY="any-long-random-string"     # Windows PowerShell
   ```
   ```bash
   export DJANGO_SECRET_KEY="any-long-random-string"   # macOS / Linux
   ```

5. **Set up the database** 
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Start the server**
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000/

## Roles
- **Admin:** a superuser, or a member of the `Admin` group.
- **Student:** anyone who signs up through the sign-up page.

## Notes
- This is a learning project. `DEBUG = True` is intended for local development only.

Developed as a Web Technology lab project.
Version control: Git and GitHub, using feature branches.
