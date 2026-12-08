
# Student Placement Management System

A web-based application designed to simplify and manage student placement activities.

## Features

- Student registration and login
- Admin login and management
- Student profile management
- Job posting and job listings
- Student job applications
- Application status tracking
- Interview management
- Placement records
- Reports and dashboards

## Technologies Used

- Python
- Django
- HTML
- CSS
- JavaScript
- PostgreSQL

## Project Structure

```text
studentplacementsolution/
├── manage.py
├── studentplacementproject/
├── StudentPlacementApp/
├── templates/
├── static/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Student-Placement-Management-System
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file and configure the required settings.

### 6. Run database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Author

Add your name and GitHub profile link here.
