# MailWave ✉️

> A Gmail-inspired web email platform built with **Flask**, featuring internal user-to-user messaging, **WhatsApp-style read receipts**, an automated **Career Hub**, file attachments, and a **one-time token password reset flow**.

---

## ✨ Features Implemented

### 🔐 Authentication & Account Recovery
- **Sign Up & Sign In:** Account registration (`name`, unique `email`, minimum 8-character password hashed via `Werkzeug`) and session management with `Flask-Login`.
- **Forgot Password & Token Reset (`/forgot-password`, `/reset-password/<token>`):**
  - Generates cryptographically random, single-use reset tokens (`secrets.token_urlsafe(32)`) stored as **SHA-256 hashes** (`PasswordResetToken`) with a **30-minute expiration**.
  - Automatically invalidates any previous unused reset tokens when a new reset is requested.
  - Enforces password length (8+ characters) and confirmation matching before updating credentials.
  - In Flask `debug` mode, displays a **local development reset link** directly on the page (and logs it to stdout) since external SMTP delivery is not configured.

### 📬 Gmail-Style Mailbox & Actions
- **Folders:** `Inbox` (with live unread count), `Starred`, `Sent`, `Drafts`, `Spam`, `Trash`, and `Settings`.
- **Compose & Drafts:** Send messages to registered MailWave users, attach files, add optional labels, or save and resume drafts anytime.
- **Search:** Filter Inbox messages by subject or body (`?q=...`).
- **Message Actions:** Star/unstar, mark as unread, move to Trash, toggle Spam, and view full message metadata in a clean Gmail-like layout.

### ✓✓ WhatsApp-Style Read Receipts
- **Delivered vs. Read:** Senders see a single grey tick (`✓ Delivered`) until the recipient opens the email, which updates to blue double ticks (`✓✓ Read`) with the exact UTC timestamp.
- **Read Status API:** `/email/<id>/status` returns JSON (`message_id`, `status`, `read_at`) for sent messages.
- **Privacy Control:** Recipients can enable or disable read receipts anytime in **Settings** (`/settings`).

### ✦ Career Hub (`/career`)
- **Automatic Categorization:** On send (and via a lightweight startup backfill for older messages), MailWave scans message subjects and bodies and tags matching emails as **Job**, **Internship**, or **Certification** without removing them from Inbox or Sent.
- **Dashboard & Filters:** Displays live category count cards and lets you filter by category (`All`, `Job`, `Internship`, `Certification`) and direction (`Sent + Received`, `Received`, `Sent`).

### 📎 File Attachments
- Supports attachments up to **15 MB** (`MAX_CONTENT_LENGTH`) with an extension allowlist: `pdf`, `png`, `jpg`, `jpeg`, `txt`, `doc`, `docx`, `xls`, `xlsx`, `csv`, `zip`.
- Stored locally in `uploads/` with randomized hex prefixes (`secrets.token_hex(16)`) and served via access-checked download routes (`/attachment/<id>`).

---

## 🛠 Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.10+, Flask 3 |
| ORM & Database | Flask-SQLAlchemy (SQLite default, MySQL supported) |
| Authentication | Flask-Login, Werkzeug password hashing |
| Frontend | Jinja2 Templates, custom responsive CSS (`static/style.css`) |

---

## ⚠️ Important Scope
MailWave is an **internal email platform**: users can send and receive messages with other accounts registered inside MailWave. It does **not** connect to Gmail/IMAP or deliver emails to external internet addresses without adding an external mail provider (SMTP/API) and domain authentication (SPF/DKIM/DMARC).

A read receipt records when a recipient opens a message inside MailWave while read receipts are enabled in their settings.

---

## 🚀 Getting Started

### Run on Windows (PowerShell)
1. Install **Python 3.10** or newer.
2. Open a terminal inside the `mailwave_app` folder:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python app.py
   ```
3. Open **http://127.0.0.1:5000** in your browser.

### Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

---

## 🧪 Quick Walkthrough to Test Everything
1. **Register two accounts** (e.g., `alice@mailwave.local` and `bob@mailwave.local`).
2. **Send a career email** from Alice to Bob with a subject like `"Software Engineer Internship Offer"` and an attachment.
3. **Check Sent & Career Hub** as Alice: you'll see `✓ Delivered` and the `Internship` tag.
4. **Sign in as Bob** and open the message from Alice's Inbox (or check Career Hub).
5. **Return to Alice's Sent folder** to see `✓✓ Read` with the read timestamp.
6. **Test Forgot Password:** Sign out, click **Forgot password?** on `/login`, enter an email, and use the local one-time reset link to set a new password.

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
│   ├── mailbox.html           # Shared folder view (Inbox, Sent, Drafts, Starred, Spam, Trash)
│   ├── compose.html           # New message / draft editor with labels & attachments
│   ├── view_email.html        # Message detail view & sender read-receipt panel
│   ├── career.html            # Career Hub dashboard with category & direction filters
│   └── settings.html          # Read-receipt privacy settings
└── uploads/                   # Local attachment storage (gitignored)
```

---

## 🗄 Database Configuration
SQLite is used automatically by default (`mailwave.db` is created on first run, along with lightweight startup schema checks).

To use **MySQL**:
1. Install a compatible driver:
   ```bash
   pip install pymysql
   ```
2. Set `DATABASE_URL` (see `.env.example`):
   ```text
   DATABASE_URL=mysql+pymysql://USER:PASSWORD@localhost/mailwave
   ```
3. Create the empty `mailwave` database first, then run `python app.py`.

---

## 🔒 Production Security Checklist
This project is a development starter and is **not production-ready** out of the box. Before deploying publicly:
- Set a strong random `SECRET_KEY` via environment variables.
- Disable Flask `debug` mode (`debug=False`).
- Add CSRF protection to all POST forms (e.g., `Flask-WTF`).
- Serve over HTTPS with secure session cookie flags and rate limiting.
- Replace the local debug password-reset preview with real transactional email delivery.
- Validate uploaded file contents, scan uploads, and store files outside the web app directory.
- Use database migrations (`Flask-Migrate` / `Alembic`), pagination, and real email verification.
