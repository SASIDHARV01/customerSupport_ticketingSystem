Customer Support Ticketing System

This is a full-stack web application built with Django for managing customer support tickets. It provides distinct portals for customers, support agents, and admins to create, manage, track, and analyze support requests efficiently.

Key Features
Customer Portal:
User sign-up (as Customer, Agent, or Admin), login, and splash page.
Submit new support tickets with category, priority, and description.
View ticket history and track ticket status in real-time.
Add replies/comments to tickets.

Agent Portal:
View a dashboard of all tickets assigned to them.
Filter assigned tickets by status, priority, etc.
View ticket details, add internal notes, and post public replies.
Update ticket status (e.g., 'In Progress', 'Resolved').

Admin Portal:
Has all Agent permissions.
View a dashboard of all tickets in the system.
Filter tickets by status, priority, category, or agent.
Assign unassigned tickets to available agents.
Analytics Dashboard: View charts for ticket volume, agent performance, and ticket distribution by category/priority.

Technology Stack
Backend: Python, Django
Frontend: HTML, Tailwind CSS, JavaScript
Database: PostgreSQL (psycopg2)
Data Visualization: Chart.js
Security: python-dotenv for managing environment variables.
Virtual Environment: venv (named css_venv)

Setup and Installation Guide
Follow these steps to set up and run the project on your local machine. All commands are run from the project's root directory.
1. Prerequisites
Before you begin, ensure you have the following installed:
Python 3.10+
Git
PostgreSQL (The database service must be running).
2. Clone the Repository
git clone <your-github-repository-url>
cd support_system
3. Set Up the Virtual Environment
This project uses a virtual environment named css_venv.
On macOS / Linux:
python3 -m venv css_venv
source css_venv/bin/activate

On Windows:
python -m venv css_venv
.\css_venv\Scripts\activate

(From now on, all commands assume your virtual environment is activated).

4. Install Python Requirements
First, create a requirements.txt file if it's not already in the project:
pip freeze > requirements.txt
Then, install all required packages:
pip install -r requirements.txt

5. Set Up PostgreSQL
You need to create a new database for this project.
Open your PostgreSQL command-line tool (psql) or a GUI like pgAdmin.
Create a new database. We'll use the name support_system_db as defined in our settings.
Run the following SQL command:
CREATE DATABASE support_system_db;
Ensure you have a PostgreSQL user and password that can access this database. For local development, this is often the default postgres user.

6. Set Up Environment Variables
This project uses a .env file to keep secrets secure.
In the project root (at the same level as manage.py), create a new file named .env.
Copy the contents of your existing .env file (or the template below) into it.
Fill in your actual database credentials and Django SECRET_KEY.
.env Template:
# Your real Django SECRET_KEY (copy from your old settings.py)
SECRET_KEY="django-insecure-your-key-here..."
# Your PostgreSQL Database Credentials
DB_NAME="support_system_db"
DB_USER="your-postgres-username"
DB_PASSWORD="your-postgres-password"
DB_HOST="localhost"
DB_PORT="5432"

7. Run Database Migrations
This will create all the tables (User, Ticket, Comment, etc.) in your new database.
python manage.py makemigrations
python manage.py migrate

8. Create a Superuser (Admin)
To log in as an Admin, you must create a superuser.
python manage.py createsuperuser
Follow the prompts to create your admin username and password. When prompted for role, you can leave it blank (as superusers bypass role checks) or set it to admin.
9. Run the Project
You are all set! Run the development server:
python manage.py runserver
The project will be available at http://127.0.0.1:8000/.
How to Use
Main Splash Page: http://127.0.0.1:8000/
From here, you can Login or Register.

Customer Portal:
Register a new user with the 'Customer' role.
After logging in, you will be directed to /customer/dashboard/ to create and view your tickets.

Agent / Admin Portal:
Use the superuser you created, or register a new user with the 'Agent' or 'Admin' role.
After logging in, you will be directed to the main staff dashboard: /support/tickets/.
If you are an Admin, you can access the analytics page at: /support/analytics/.
