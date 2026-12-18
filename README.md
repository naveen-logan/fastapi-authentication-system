# Secure Authentication System

A secure authentication system built using FastAPI and PostgreSQL.

## Features

- User Registration and Login
- Password Hashing using Bcrypt
- JWT Authentication
- Role-Based Access Control (RBAC)
- Two-Factor Authentication (2FA) using TOTP
- Google OAuth 2.0 Login
- PostgreSQL Database Integration

## Technologies Used

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- JWT
- Bcrypt
- Google OAuth 2.0
- PyOTP

## Installation

1. Clone or download this project.

2. Create a virtual environment:

python -m venv venv

3. Activate it on Windows:

.\venv\Scripts\Activate.ps1

4. Install dependencies:

pip install -r requirements.txt

5. Create a `.env` file using `.env.example` and configure your database credentials, secret key, and Google OAuth credentials.

6. Start the server:

uvicorn app.main:app --reload

7. Open Swagger documentation:

http://127.0.0.1:8000/docs

## Security

- Secrets and database credentials are stored in environment variables.
- The `.env` file must not be committed to GitHub.