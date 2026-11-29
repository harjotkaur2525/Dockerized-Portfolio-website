# Harjot Kaur - Dockerized Portfolio

A multi-page personal portfolio with a small Flask backend, SQLite storage, a protected admin area, and Docker Compose. The existing HTML/CSS/JavaScript pages remain the public website.

## Features

- Existing static portfolio pages served by Nginx.
- Flask backend for contact form submissions and admin functions.
- SQLite database for contact messages and project records.
- Admin login, project create/edit/delete, and file uploads.
- Optional Gmail notifications through SMTP.
- Nginx reverse-proxies `/api/`, `/admin/`, and `/health` to Flask.
- Docker Compose with persistent database and upload volumes.
- GitHub Actions checks Python syntax and builds the containers.

## Requirements

- Docker Desktop or Docker Engine with the Compose plugin.
- A web browser.
- Gmail App Password only if email notifications are required.

## Run locally

1. Copy `.env.example` to `.env`.
2. Edit `.env` and set a long random `SECRET_KEY`, a private admin username, and a strong admin password.
3. For email, enable 2-Step Verification in your Google account and create an App Password. Put that App Password in `MAIL_PASSWORD`. Do not use your normal Gmail password.
4. Start the services:

   ```bash
   docker compose up --build -d
   ```

5. Open the portfolio at [http://localhost:8080](http://localhost:8080).
6. Open the admin page at [http://localhost:8080/admin/login](http://localhost:8080/admin/login).

## Useful commands

```bash
docker compose ps
docker compose logs -f
docker compose down
docker compose up --build -d
```

The database and uploaded files are stored in named Docker volumes. Running `docker compose down` keeps those volumes. To delete the stored data as well, use `docker compose down -v`.

## Contact form

The contact API stores each valid message in SQLite. If Gmail SMTP values are configured, it also emails the message to `CONTACT_RECEIVER`. If email is not configured or delivery fails, the message remains saved in the database.

## Admin

Set `ADMIN_USERNAME` and `ADMIN_PASSWORD` in your private `.env` file before starting the application. The admin area supports adding, editing, and deleting project entries, viewing contact messages, and uploading PNG, JPG, WEBP, and PDF files up to 5 MB. To activate the home page resume button, upload your resume using the exact filename `resume.pdf`.

Uploaded files are stored in a persistent volume and can be served under `/uploads/<filename>`. Only upload files you trust.

## Security notes

- Never commit `.env` or real credentials.
- Use a unique long `SECRET_KEY` and a strong admin password.
- Gmail requires an App Password; do not put it in source code.
- Login and contact routes have basic rate limits, and admin forms use CSRF protection.
- HTTPS is required before setting `COOKIE_SECURE=true`.
- Before exposing the admin area to the public internet, configure HTTPS, backups, firewall rules, and regular dependency updates.

## CI

GitHub Actions runs on pushes to `main` and `portfolio-upgrade`, and on pull requests to `main`. It checks Python syntax and builds the Docker images.

## Current scope

This repository provides a simple project/contact CMS foundation. The existing portfolio pages are still maintained as HTML files; project records created in the admin dashboard are available through `GET /api/projects`. The admin upload feature stores files but does not automatically replace the resume link or existing page images.
