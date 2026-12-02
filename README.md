# ✉️ MailWave

**Gmail-Inspired Email Platform with WhatsApp-Style Read Receipts, Career Hub & Secure Password Reset**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?logo=flask&logoColor=white)
![Flask-SQLAlchemy](https://img.shields.io/badge/Flask--SQLAlchemy-3.1%2B-D71F00?logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Default%20DB-003B57?logo=sqlite&logoColor=white)
![HTML5 & CSS3](https://img.shields.io/badge/HTML5%20%26%20CSS3-Jinja2%20UI-E34F26?logo=html5&logoColor=white)
![Werkzeug](https://img.shields.io/badge/Werkzeug-3.0%2B-4B8BBE?logo=python&logoColor=white)

> 📬 A full-stack Gmail-style internal email web application built with Flask, combining clean inbox organization, WhatsApp-style read receipts, automated Career Hub classification, secure file attachments, and one-time token password recovery.

**Developed by Monisha**  
GitHub: [Monisha](https://github.com/Monishanair2007)

---

## 📌 Project Overview

**MailWave** is an internal web-based email platform designed to deliver a familiar Gmail-inspired interface with real-time delivery/read status tracking and automated career email sorting.

The platform brings together modular authentication, relational message storage, and keyword-driven classification to support:

- 📧 **Internal User-to-User Messaging** across `Inbox`, `Sent`, `Drafts`, `Starred`, `Spam`, and `Trash`
- ✓✓ **WhatsApp-Style Read Receipts** showing `✓ Delivered` and `✓✓ Read` with exact UTC timestamps and user privacy controls
- ✦ **Smart Career Hub** automatically categorizing **Job**, **Internship**, and **Certification** emails
- 🔐 **Account Security & Recovery** featuring hashed passwords and SHA-256 single-use **Forgot Password** reset links
- 📎 **Safe File Attachments** supporting up to 15 MB uploads across allowlisted document, image, and archive formats

---

## 💻 Languages & Technologies Used

| Category | Language / Technology | Role in MailWave |
| --- | --- | --- |
| **Backend Language** | **Python 3.10+** | Core server logic, routing, authentication, reset tokens, file uploads, and Career Hub keyword engine (`app.py`) |
| **Markup & Templating** | **HTML5 & Jinja2** | Server-rendered pages built on a shared layout (`templates/base.html` and 9 feature templates) |
| **Styling & Layout** | **CSS3** | Responsive Gmail-inspired UI, sidebar navigation, auth cards, tick indicators, and Career Hub cards (`static/style.css`) |
| **Database & Queries** | **SQL (SQLite default / MySQL optional)** | Relational persistence (`mailwave.db` by default, or MySQL via `DATABASE_URL`) |
| **Web Framework** | **Flask (`>=3.0,<4`)** | Request/response routing, form handling, flash alerts, JSON status API, and file serving |
| **ORM** | **Flask-SQLAlchemy (`>=3.1,<4`)** | `User`, `Message`, and `PasswordResetToken` models plus startup schema checks |
| **Session Management** | **Flask-Login (`>=0.6,<1`)** | Cookie sessions, `@login_required` route protection, and `current_user` context |
| **Security & Crypto** | **Werkzeug (`>=3.0,<4`), `hashlib`, `secrets`** | Password hashing, sanitized upload filenames (`secure_filename`), and SHA-256 hashed one-time reset tokens |

---

## ✨ Key Features Included

### 🔐 1. Authentication & Forgot Password Flow
- **Registration & Login (`/register`, `/login`, `/logout`):** Validates name, unique email, and minimum 8-character password hashed with Werkzeug.
- **Forgot Password (`/forgot-password`):** Generates a 256-bit random token (`secrets.token_urlsafe(32)`), stores only its **SHA-256 hash** with a **30-minute expiration**, and invalidates any previous unused tokens for that user.
- **Password Reset (`/reset-password/<token>`):** Verifies token validity and single-use status, enforces 8+ character length and confirmation matching, updates the password hash, and marks the token used.
- **Local Dev Helper:** Since external SMTP is not configured, Flask `debug` mode displays the one-time reset link directly on the `/forgot-password` page (and prints it to the server console).

### 📬 2. Gmail-Style Mailbox & Organization
- **Folders:** `Inbox` (with live unread counter), `Starred`, `Sent`, `Drafts`, `Spam`, `Trash`, and `Settings`.
- **Search:** Case-insensitive Inbox search across email subjects and message bodies (`?q=`).
- **Compose & Drafts (`/compose`):** Send mail to registered MailWave accounts, add optional labels, attach files, or save drafts and resume editing later (`/compose?draft=<id>`).
- **Per-Message Actions:** Star/unstar, mark received messages as unread, move to Trash, or toggle Spam.

### ✓✓ 3. WhatsApp-Style Read Receipts
- **Sender Tracking:** Displays `✓ Delivered` until the recipient opens the email, then updates to blue `✓✓ Read` with the UTC timestamp.
- **Status Endpoint:** `GET /email/<id>/status` returns JSON (`message_id`, `status`, `read_at`) for sent messages.
- **Privacy Toggle (`/settings`):** Users can turn **Allow read receipts** on or off at any time.

### ✦ 4. Career Hub (`/career`)
- **Keyword Classification:** Automatically classifies sent messages (and backfills older database messages on startup) into **Job**, **Internship**, or **Certification** without removing them from Inbox or Sent.
- **Interactive Filters:** Summary cards and filter chips by category (`All`, `Job`, `Internship`, `Certification`) and direction (`Sent + Received`, `Received`, `Sent`).

### 📎 5. File Attachments
- **Limits & Allowlist:** Up to **15 MB** per upload (`MAX_CONTENT_LENGTH`) for `.pdf`, `.png`, `.jpg`, `.jpeg`, `.txt`, `.doc`, `.docx`, `.xls`, `.xlsx`, `.csv`, and `.zip`.
- **Protected Downloads (`/attachment/<id>`):** Files are saved in `uploads/` with randomized hex prefixes and served only to the message's sender or recipient.

---

## 🗃️ Database Models & Routes Reference

### Database Tables (`app.py`)
- **`User`**: `id`, `name`, `email` (unique, indexed), `password_hash`, `read_receipts_enabled`, `created_at`
- **`Message`**: `id`, `sender_id`, `recipient_id`, `subject`, `body`, `sent_at`, `read_at`, `is_draft`, `sender_deleted`, `recipient_deleted`, `sender_starred`, `recipient_starred`, `sender_spam`, `recipient_spam`, `attachment_name`, `attachment_disk_name`, `label`, `career_category`
- **`PasswordResetToken`**: `id`, `user_id`, `token_hash` (SHA-256), `expires_at`, `used_at`, `created_at`

### Application Routes (`app.py`)

| Route | Methods | Description |
| --- | --- | --- |
| `/` | `GET` | Redirects to `/inbox` if authenticated, otherwise `/login` |
| `/register` | `GET`, `POST` | Registers a new MailWave user and logs in |
| `/login` | `GET`, `POST` | Authenticates user credentials and opens a session |
| `/forgot-password` | `GET`, `POST` | Creates a 30-min one-time reset token (with dev link preview in debug mode) |
| `/reset-password/<token>` | `GET`, `POST` | Validates token, checks password confirmation, updates password |
| `/logout` | `GET` | Signs out the current user |
| `/inbox` | `GET` | Displays received messages, unread count, and `?q=` search results |
| `/sent` | `GET` | Displays sent messages with `✓ Delivered` / `✓✓ Read` badges |
| `/drafts` | `GET` | Displays saved drafts |
| `/starred` | `GET` | Displays starred sent and received messages |
| `/career` | `GET` | Career Hub dashboard with category and direction filters |
| `/spam` | `GET` | Displays messages marked as spam |
| `/trash` | `GET` | Displays messages moved to trash |
| `/compose` | `GET`, `POST` | Sends messages, saves/edits drafts, runs career classification, saves attachments |
| `/email/<id>` | `GET` | Opens message detail and records `read_at` if receipts are enabled |
| `/email/<id>/star` | `POST` | Toggles star flag for the current user |
| `/email/<id>/trash` | `POST` | Moves message to trash for the current user |
| `/email/<id>/spam` | `POST` | Toggles spam flag for the current user |
| `/email/<id>/unread` | `POST` | Clears `read_at` on a received message |
| `/email/<id>/status` | `GET` | Returns JSON read-receipt status for a sent message |
| `/settings` | `GET`, `POST` | Saves the user's read-receipt preference |
| `/attachment/<id>` | `GET` | Downloads a message attachment after authorization check |

---

## ⚠️ Important Scope
MailWave is an **internal email platform**: messages are exchanged between accounts registered inside this app and stored locally. It does **not** connect to external Gmail/IMAP servers or deliver mail to external email addresses without integrating an SMTP provider or transactional email API along with SPF/DKIM/DMARC records.

---

## 🚀 Getting Started

### Windows (PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Then open **http://127.0.0.1:5000** in your browser.

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

---

## 🧪 Quick Feature Walkthrough
1. **Register two accounts** (e.g., `alice@mailwave.local` and `bob@mailwave.local`).
2. **Send a career message** from Alice to Bob (e.g., subject: `"Software Engineer Internship Offer"`) with an attachment.
3. **Inspect Sent & Career Hub** as Alice (`✓ Delivered` + `Internship` badge).
4. **Sign in as Bob** and open the message from Inbox.
5. **Return to Alice's Sent folder** to see `✓✓ Read` with the UTC timestamp.
6. **Test Forgot Password:** Sign out, click **Forgot password?** on `/login`, enter an email, and follow the one-time reset link to set a new password.

---

## 📁 Project Structure

```text
mailwave_app/
├── app.py                     # Models, auth, password reset, routes, Career Hub & read receipts
├── requirements.txt           # Python dependencies
├── .env.example               # Example environment configuration
├── .gitignore                 # Excludes .venv, mailwave.db, uploads, and caches
├── static/
│   └── style.css              # Responsive Gmail-inspired UI & Career Hub styling
├── templates/
│   ├── base.html              # App shell, sidebar navigation, search bar & flash messages
│   ├── login.html             # Sign-in page with Forgot password link
│   ├── register.html          # Account registration page
│   ├── forgot_password.html   # Password reset request & local dev link preview
│   ├── reset_password.html    # New password & confirmation form
│   ├── mailbox.html           # Folder view (Inbox, Sent, Drafts, Starred, Spam, Trash)
│   ├── compose.html           # Compose / draft editor with labels & attachments
│   ├── view_email.html        # Message detail view & sender read-receipt panel
│   ├── career.html            # Career Hub dashboard with category & direction filters
│   └── settings.html          # Read-receipt privacy settings
└── uploads/                   # Local attachment storage (.gitkeep tracked; uploads gitignored)
```

---

## 🗄️ Database Configuration
SQLite (`mailwave.db`) is created automatically on startup. To use **MySQL**:
1. Install a driver: `pip install pymysql`
2. Set `DATABASE_URL` (see `.env.example`):
   ```text
   DATABASE_URL=mysql+pymysql://USER:PASSWORD@localhost/mailwave
   ```
3. Create the `mailwave` database first, then run `python app.py`.

---

## 🔒 Production Security Checklist
This project is a development starter and is **not production-ready** out of the box. Before deploying publicly:
- Set a strong random `SECRET_KEY` via environment variables.
- Turn off Flask `debug` mode (`debug=False`).
- Add CSRF protection to forms (e.g., `Flask-WTF`).
- Use HTTPS, secure session cookies, rate limiting, and real email verification.
- Replace the local debug reset link with real transactional email delivery.
- Scan uploaded files and store them outside the web root.
- Use `Flask-Migrate`/`Alembic` for database migrations and add pagination.
