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

## 💻 Languages & Technologies Used

| Category | Language / Tool | Details |
| --- | --- | --- |
| **Programming Language** | **Python (3.10+)** | Core backend logic, routing, authentication, password reset tokens, file handling, and keyword classification (`app.py`) |
| **Markup & Templating** | **HTML5 & Jinja2** | Server-rendered UI templates using template inheritance (`templates/base.html` and 9 page templates) |
| **Styling** | **CSS3** | Custom responsive layout, Gmail-inspired sidebar/mailbox rows, auth cards, read-receipt ticks, and Career Hub badges (`static/style.css`) |
| **Database & Querying** | **SQL (SQLite default / MySQL optional)** | Relational data persisted via SQLAlchemy ORM (`mailwave.db` by default, or MySQL via `DATABASE_URL`) |
| **Web Framework** | **Flask (`>=3.0,<4`)** | Routing, request/form handling, flash messages, JSON endpoints, and file downloads |
| **ORM** | **Flask-SQLAlchemy (`>=3.1,<4`)** | Database models (`User`, `Message`, `PasswordResetToken`), queries, and startup schema check |
| **Session Auth** | **Flask-Login (`>=0.6,<1`)** | User session management, `@login_required` protection, and `current_user` context |
| **Security & Hashing** | **Werkzeug (`>=3.0,<4`), `hashlib`, `secrets`** | Password hashing (`generate_password_hash` / `check_password_hash`), secure filenames, and SHA-256 hashed reset tokens |

---

## 🗃️ Database Models & Complete Routes Reference

### Database Tables (`app.py`)
- **`User`**: Stores `id`, `name`, `email` (unique, indexed), `password_hash`, `read_receipts_enabled` (default `True`), and `created_at`.
- **`Message`**: Stores `id`, `sender_id`, `recipient_id`, `subject`, `body`, `sent_at`, `read_at`, `is_draft`, per-side flags (`sender_deleted`, `recipient_deleted`, `sender_starred`, `recipient_starred`, `sender_spam`, `recipient_spam`), `attachment_name`, `attachment_disk_name`, `label`, and `career_category`.
- **`PasswordResetToken`**: Stores `id`, `user_id`, `token_hash` (SHA-256), `expires_at` (30-minute window), `used_at` (single-use tracking), and `created_at`.

### Application Routes (`app.py`)

| Route | Methods | Purpose |
| --- | --- | --- |
| `/` | `GET` | Redirects to `/inbox` if signed in, otherwise `/login` |
| `/register` | `GET`, `POST` | Creates a new MailWave account (8+ char password) and signs in |
| `/login` | `GET`, `POST` | Authenticates user credentials and starts session |
| `/forgot-password` | `GET`, `POST` | Generates a 30-min one-time reset token (with local dev link preview in debug mode) |
| `/reset-password/<token>` | `GET`, `POST` | Validates reset token, checks password match (8+ chars), updates password, marks token used |
| `/logout` | `GET` | Logs out the current user |
| `/inbox` | `GET` | Lists received mail (supports `?q=` search on subject/body) and unread count |
| `/sent` | `GET` | Lists sent messages with `✓ Delivered` / `✓✓ Read` status |
| `/drafts` | `GET` | Lists saved drafts for editing and sending |
| `/starred` | `GET` | Lists starred sent and received messages |
| `/career` | `GET` | Career Hub dashboard with `category` (`Job`, `Internship`, `Certification`) and `direction` (`All`, `Received`, `Sent`) filters |
| `/spam` | `GET` | Lists messages marked as spam |
| `/trash` | `GET` | Lists messages moved to trash |
| `/compose` | `GET`, `POST` | Composes/sends mail, saves drafts (`?draft=<id>`), classifies career keywords, and handles uploads |
| `/email/<id>` | `GET` | Opens a message and records `read_at` if recipient has read receipts enabled |
| `/email/<id>/star` | `POST` | Toggles star status for sender or recipient |
| `/email/<id>/trash` | `POST` | Moves a message to trash for the current user |
| `/email/<id>/spam` | `POST` | Toggles spam status for the current user |
| `/email/<id>/unread` | `POST` | Clears `read_at` to mark a received message as unread |
| `/email/<id>/status` | `GET` | JSON endpoint returning `message_id`, `status` (`Read`/`Delivered`), and `read_at` |
| `/settings` | `GET`, `POST` | Updates user read-receipt preference (`read_receipts_enabled`) |
| `/attachment/<id>` | `GET` | Downloads a message attachment after verifying sender/recipient access |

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
