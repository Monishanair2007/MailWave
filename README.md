# MailWave — Gmail-style email app starter

MailWave is a learning project that demonstrates a Gmail-inspired email interface with internal user-to-user messaging and WhatsApp-style read receipts.

## Included
- Registration, login and logout
- Inbox, Sent, Drafts, Starred, Spam and Trash
- Compose and save drafts
- Search inbox by subject/body
- File attachments (15 MB max; allowlisted extensions)
- Mark as read when recipient opens a message
- Sender-side read status with blue double ticks and timestamp
- Receiver setting to disable read receipts
- Mark unread, star, spam and trash actions

## Important scope
This starter is an **internal email platform**: users can send messages to other registered MailWave accounts. It does not connect to Gmail or deliver messages to arbitrary external email addresses. External delivery requires a properly configured SMTP provider or a mail service integration, domain authentication (SPF/DKIM/DMARC), bounce handling, rate limits and abuse controls.

A read receipt records that the message was opened in this app while the recipient has receipts enabled. It cannot prove that a person read every word. Notifications, previews and external clients are outside this app's visibility.

## Run on Windows
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create a virtual environment:
   `py -m venv .venv`
4. Activate it:
   `.venv\\Scripts\\activate`
5. Install packages:
   `pip install -r requirements.txt`
6. Run:
   `python app.py`
7. Open `http://127.0.0.1:5000`

Register two accounts using different email addresses. Send a message from account 1 to account 2. Open the message while logged into account 2. Return to account 1's Sent folder to see the blue ticks.

## Career Hub categorization
MailWave checks message subjects and bodies for career-related keywords when a message is sent. It classifies likely messages as Job, Internship or Certification and displays them in the Career Hub without removing them from Inbox or Sent. Existing messages are classified on application startup after the database column is added. This is a keyword-based starter, not AI; review results because false positives and missed messages are possible.

## Database
SQLite is used by default and `mailwave.db` is created automatically. For MySQL:
- Install a compatible driver: `pip install pymysql`
- Set `DATABASE_URL` to `mysql+pymysql://USER:PASSWORD@localhost/mailwave`
- Create the database first.

## Production security checklist
This is a development starter, not production-ready. Before deployment:
- Set a strong random `SECRET_KEY` in environment variables.
- Turn off Flask debug mode.
- Add CSRF protection to forms (e.g. Flask-WTF).
- Use HTTPS, secure cookie settings, rate limiting and email verification.
- Validate uploaded file contents, scan files, and store them outside the public web root.
- Add password reset, account recovery, audit logging and abuse reporting.
- Use database migrations (Flask-Migrate/Alembic).
- Add pagination, message threading, multi-recipient support and robust search.
- Use a real mail delivery provider for external addresses.

## Main code
- `app.py`: models, authentication, routes and read-receipt logic
- `templates/`: user interface
- `static/style.css`: styling
- `uploads/`: private local attachment storage
