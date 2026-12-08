
# ✦ NEXZORA – Job Portal Web Application

### Your Potential. Your Future.

NEXZORA is a web-based job portal designed to connect job seekers with employers through a simple, interactive, and user-friendly platform.

The application allows job seekers to explore opportunities and apply for jobs, employers to publish and manage job listings, and administrators to monitor and manage the platform.

## 🌐 Live Application

https://nexzora.onrender.com

## 💻 GitHub Repository

https://github.com/lasya25bce10521-pixel/NEXZORA

## ✨ Key Features

### 1. Job Seeker
- User registration and secure login.
- Browse available job opportunities.
- Search jobs by title, company, location, and category.
- View detailed job descriptions.
- Apply for job opportunities.
- Save jobs for later.
- Manage personal profile.
- Upload profile picture and resume.
- Track application status.

### 2. Employer
- Employer registration and login.
- Post new job opportunities.
- Edit and delete job listings.
- Manage posted jobs.
- View applicants for posted jobs.
- Update application statuses.

### 3. Administrator
- Secure administrator login.
- View platform statistics.
- Manage registered users.
- Search and filter users.
- Suspend and activate user accounts.
- Manage job listings.
- Close, reactivate, and delete jobs.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| HTML5 | Page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Client-side interactions |
| Flask-SQLAlchemy | Database integration |
| SQLite | Local development database |
| PostgreSQL | Production database |
| Git & GitHub | Version control |
| Render | Cloud deployment |

## 📁 Project Structure

```text
NEXZORA/
│
├── frontend/
├── instance/
├── routes/
│   ├── auth.py
│   ├── dashboard.py
│   ├── jobs.py
│   └── profile.py
│
├── static/
│   ├── css/
│   ├── images/
│   └── js/
│
├── templates/
│
├── app.py
├── config.py
├── extensions.py
├── models.py
├── create_admin.py
├── seed.py
├── update_database.py
├── requirements.txt
├── Procfile
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the repository

```bash
git clone https://github.com/lasya25bce10521-pixel/NEXZORA.git
cd NEXZORA
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the application

```bash
python app.py
```

Open your browser and visit:

http://127.0.0.1:5000


## 🗄️ Database

NEXZORA uses Flask-SQLAlchemy for database operations.

- SQLite is used for local development.
- PostgreSQL is used for production deployment on Render.
- User accounts, job listings, applications, and saved jobs are stored in the database.

### Database Included in Submission

A clean SQLite database is provided in:

`submission_database/nexzora_submission.db`

It contains the application database tables with no personal user records. The application automatically creates database tables when initialized.


## 🚀 Deployment

The application is deployed using Render.

Live URL: https://nexzora.onrender.com

## 🔐 Security Features

- Password hashing.
- Role-based access control.
- Protected user accounts.
- Suspended account login prevention.
- Environment-based configuration for sensitive credentials.

## 🎯 Project Objective

The main objective of NEXZORA is to develop a centralized job portal that simplifies the recruitment process by providing separate functionalities for job seekers, employers, and administrators.

## 👩‍💻 Developed By

**Lasya Satti**

B.Tech – Computer Science and Engineering (Core)

VIT Bhopal University

## 📌 Project Type

Academic Full-Stack Web Development Project
