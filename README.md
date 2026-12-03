# PeopleGrow — Employee Training Management System

A responsive Employee Training Management System built with Flask, SQLAlchemy and PostgreSQL. PeopleGrow helps organisations manage employees, administrators, training programmes, assignments and learning progress through a modern web-based platform.

## Main Capabilities

### Head Administrator
- Dedicated executive dashboard with organisation-wide statistics.
- Create and manage administrator and employee accounts.
- Oversee organisation users and account activity.
- Monitor training programmes and assignments.
- Access feedback insights and reports.
- Publish organisation-wide announcements.
- Access executive management shortcuts.

### Administrator
- Secure sign-in and role-based access.
- Dashboard with employee, programme, assignment and completion statistics.
- Create and edit training programmes.
- Create employee accounts.
- Activate or deactivate employee accounts.
- Assign training programmes to employees.
- Review assignment progress.
- Publish organisation-wide announcements.
- Access employee feedback insights.

### Employee
- Personal learning dashboard.
- Browse the training catalogue and enrol in programmes.
- View assigned learning paths.
- Update training progress (0%, 25%, 50%, 75%, 100%).
- Read organisation announcements.
- Update profile details and change password.
- Submit training feedback.

## Security and Data Management

- Passwords are stored using Werkzeug password hashing.
- SQLAlchemy manages application data.
- PostgreSQL is supported for hosted deployment.
- SQLite is supported for local development.
- Session-based authentication and role-based access protect application routes.
- Environment variables are used for secret keys and database configuration.

## Project Structure

```text
employee_training_management_system/
├── app.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── .gitignore
├── .env.example
├── README.md
├── templates/
│   ├── base.html
│   ├── landing.html
│   ├── login.html
│   ├── admin_dashboard.html
│   ├── head_admin_dashboard.html
│   ├── employee_dashboard.html
│   ├── courses.html
│   ├── course_form.html
│   ├── my_learning.html
│   ├── team.html
│   ├── employee_form.html
│   ├── enrollments.html
│   ├── announcements.html
│   ├── profile.html
│   └── error.html
└── static/
    └── style.css
```

## Run Locally (Windows / VS Code)

1. Install Python 3.11 or 3.12 and Git.
2. Download or clone the project repository.
3. Open the project folder in VS Code.
4. Open Terminal → New Terminal.
5. Create a virtual environment:

```powershell
py -m venv .venv
```

6. Activate the virtual environment:

```powershell
.venv\Scripts\activate
```

7. Install dependencies:

```powershell
pip install -r requirements.txt
```

8. Configure the environment variables in PowerShell:

```powershell
$env:SECRET_KEY="your-own-long-random-secret"
$env:ADMIN_EMAIL="admin@example.com"
$env:ADMIN_PASSWORD="your-strong-unique-password"
```

9. Start the application:

```powershell
python app.py
```

10. Open the application in your browser:

http://127.0.0.1:5000

The local database is created automatically when the application starts. The initial administrator account is created according to the application's configuration.

## Database Configuration with Supabase

1. Create a Supabase project.
2. Open the Connect section.
3. Select Session Pooler.
4. Copy the PostgreSQL connection string using port 5432.
5. Configure the connection string through the DATABASE_URL environment variable.
6. Keep the complete database connection string private.

The application uses PostgreSQL through DATABASE_URL and SQLite for local development. A Supabase service-role key or Storage bucket is not required for the current application features.

User accounts, password hashes, courses, enrolments, announcements and feedback responses are stored in the configured database.

## GitHub Repository

The source code is available in the following repository:

https://github.com/AnkitBiswas777/Employee-Training-Management-System

To upload future project changes:

```powershell
git add .
git commit -m "Update PeopleGrow application"
git push origin main
```

Never upload `.env` files, database files, passwords, secret keys or private employee information.

## Deployment Using Render

1. Visit https://render.com.
2. Sign in or create an account.
3. Select New → Web Service.
4. Connect your GitHub account.
5. Select the Employee-Training-Management-System repository.
6. Configure the following settings:

| Setting | Value |
|---|---|
| Runtime | Python 3 |
| Build Command | pip install -r requirements.txt |
| Start Command | gunicorn app:app |
| Instance Type | Free, if available |

### Environment Variables

Configure the following environment variables in Render:

| Key | Value |
|---|---|
| SECRET_KEY | A long, random secret string |
| DATABASE_URL | Your Supabase PostgreSQL connection URI |
| ADMIN_NAME | Administrator display name |
| ADMIN_EMAIL | Administrator email address |
| ADMIN_PASSWORD | A strong, unique initial password |

Save the settings and deploy the application.

Once deployment is successful, Render will provide a public website URL that can be opened in a browser.

## Important Deployment Notes

- The first administrator is created automatically if the configured administrator email does not already exist.
- Changing ADMIN_EMAIL after deployment may create another administrator account rather than modifying an existing account.
- Change the initial administrator password after the first sign-in.
- Never publish passwords, secret keys, database credentials or private employee information in a public repository.
- Never share secret keys or database connection strings in screenshots or public discussions.
- Free hosting services may have usage limits or sleep after inactivity.
- Before using the application with real employee records, additional security measures such as CSRF protection, audit logging, secure backups, verified password recovery and privacy policies should be implemented.

PeopleGrow is a functional academic project and starter application, not a certified enterprise HR management platform.

## Suggested Future Enhancements

- Training session calendar and attendance management.
- Course completion certificates.
- Online quizzes and assessments.
- Advanced training feedback and ratings.
- CSV export for HR reports.
- Email notifications.
- File attachments and document management.

## Employee Training Feedback Survey

The employee workspace includes a training feedback survey based on a 14-question questionnaire.

It collects information about:

- Department and employee experience.
- Training participation and preferred learning mode.
- Training discovery channels.
- Five experience ratings on a 1–5 scale.
- Training challenges.
- Useful platform features.
- Overall satisfaction.
- Suggestions for improvement.

Survey responses are stored in the configured database. Administrators can review feedback insights and recent responses through the Feedback Insights section.

## Database Updates

The application uses SQLAlchemy's `db.create_all()` to create database tables when required. Existing deployments should be backed up before introducing database schema changes.