# Harjot Kaur — Portfolio

A fresh rebuild of my personal portfolio using a single-page scrolling homepage, separate project case-study pages, a Flask admin area, SQLite storage and Docker Compose.

## Design

The visual system uses burgundy (#790D16), sand (#E5D3AF), ivory (#F5EFE1) and blue (#AEC4D4). The homepage contains About, Journey, Skills, Projects and Contact sections. Individual project pages are separate routes under /projects/.

## Run locally (Windows CMD)

1. Open this repository folder in CMD.
2. Create your private environment file:

   ```cmd
   copy .env.example .env
   notepad .env
   ```

3. Generate a secret key:

   ```cmd
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Put the generated value in SECRET_KEY. Set a private ADMIN_USERNAME and a strong ADMIN_PASSWORD of at least 12 characters. Never commit .env or share credentials in chat.

4. Build and start:

   ```cmd
   docker compose up --build -d
   ```

5. Open http://localhost:8080 and the admin dashboard at http://localhost:8080/admin/login.

## Admin dashboard

The protected admin area supports profile text, profile-photo and resume uploads, adding/deleting project entries, viewing/deleting contact messages. Uploaded files and SQLite data use persistent Docker volumes. Upload a PDF resume through the dashboard; the homepage resume link is updated automatically.

## Contact messages and email

The contact form always attempts to save valid messages in SQLite. SMTP notification is optional and configured once in the private .env file (not for every message). For Gmail, use an App Password rather than your normal account password. If SMTP is not configured or delivery fails, the dashboard inbox still stores the message.

## Projects

- SafeWaste AI: collaborative biomedical waste image classification project. My contributions include dataset preparation/splitting, model experiments and testing, frontend work, and camera workflow improvements.
- Buddy: AI YouTube Content Studio. The project page reflects the repository's current MVP scope and stated limitations.
- SafeWaste 2.0: a separate hardware extension placeholder. Hardware components, workflow and personal contributions must be filled in after they are confirmed; no unverified features are claimed.

## Security notes

Use a unique SECRET_KEY and strong admin password. Keep .env private. Enable COOKIE_SECURE=true only behind HTTPS. The app applies login/contact rate limits, CSRF protection to admin forms, secure upload filenames and file-type checks. Before public deployment, add HTTPS, backups, monitoring and regular dependency updates.
