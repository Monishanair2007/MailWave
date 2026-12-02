import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, abort, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "mailwave.db"))
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "txt", "doc", "docx", "xls", "xlsx", "csv", "zip"}

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please sign in to continue."

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    read_receipts_enabled = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    subject = db.Column(db.String(255), default="")
    body = db.Column(db.Text, default="")
    sent_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    read_at = db.Column(db.DateTime, nullable=True)
    is_draft = db.Column(db.Boolean, default=False, nullable=False)
    sender_deleted = db.Column(db.Boolean, default=False, nullable=False)
    recipient_deleted = db.Column(db.Boolean, default=False, nullable=False)
    sender_starred = db.Column(db.Boolean, default=False, nullable=False)
    recipient_starred = db.Column(db.Boolean, default=False, nullable=False)
    sender_spam = db.Column(db.Boolean, default=False, nullable=False)
    recipient_spam = db.Column(db.Boolean, default=False, nullable=False)
    attachment_name = db.Column(db.String(255), nullable=True)
    attachment_disk_name = db.Column(db.String(255), nullable=True)
    label = db.Column(db.String(80), nullable=True)
    career_category = db.Column(db.String(30), nullable=True, index=True)

    sender = db.relationship("User", foreign_keys=[sender_id])
    recipient = db.relationship("User", foreign_keys=[recipient_id])

class PasswordResetToken(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    token_hash = db.Column(db.String(64), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", foreign_keys=[user_id])

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def classify_career_email(subject, body):
    """Classify an email using transparent keyword rules; returns a category or None."""
    text = f"{subject or ''} {body or ''}".lower()

    keyword_groups = {
        "Certification": [
            "certificate", "certification", "certified", "credential", "course completion",
            "completion certificate", "digital badge", "skill badge", "certificate of completion"
        ],
        "Internship": [
            "internship", "intern", "summer intern", "intern role", "internship application",
            "internship offer", "internship opportunity", "industrial training"
        ],
        "Job": [
            "job opportunity", "job application", "job offer", "job opening", "career opportunity",
            "employment", "recruitment", "hiring", "shortlisted", "interview invitation",
            "interview schedule", "vacancy", "full-time role", "part-time role", "software engineer role"
        ]
    }

    scores = {category: sum(1 for keyword in keywords if keyword in text)
              for category, keywords in keyword_groups.items()}
    best_category = max(scores, key=scores.get)
    return best_category if scores[best_category] > 0 else None


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def get_message_for_user(message_id):
    msg = db.session.get(Message, message_id)
    if not msg:
        abort(404)
    if msg.sender_id != current_user.id and msg.recipient_id != current_user.id:
        abort(403)
    return msg

@app.route("/")
def home():
    return redirect(url_for("inbox") if current_user.is_authenticated else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Your account has been created.", "success")
            return redirect(url_for("inbox"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("inbox"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

def _hash_reset_token(raw_token):
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

def _get_valid_reset_token(raw_token):
    """Return an unused, unexpired PasswordResetToken for raw_token, or None."""
    if not raw_token:
        return None
    reset_token = PasswordResetToken.query.filter_by(
        token_hash=_hash_reset_token(raw_token),
        used_at=None
    ).first()
    if not reset_token:
        return None
    expires_at = reset_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        return None
    return reset_token

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("inbox"))
    dev_reset_url = None
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if not email:
            flash("Enter your email address.", "error")
        else:
            user = User.query.filter_by(email=email).first()
            if user:
                now = datetime.now(timezone.utc)
                PasswordResetToken.query.filter_by(user_id=user.id, used_at=None).update({"used_at": now})
                raw_token = secrets.token_urlsafe(32)
                reset_token = PasswordResetToken(
                    user_id=user.id,
                    token_hash=_hash_reset_token(raw_token),
                    expires_at=now + timedelta(minutes=30),
                )
                db.session.add(reset_token)
                db.session.commit()
                reset_url = url_for("reset_password", token=raw_token, _external=True)
                print(f"[MailWave] Password reset link for {user.email}: {reset_url}", flush=True)
                if app.debug:
                    dev_reset_url = reset_url
            flash("If an account with that email exists, a password reset link has been generated.", "success")
    return render_template("forgot_password.html", email=email, dev_reset_url=dev_reset_url)

@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    if current_user.is_authenticated:
        logout_user()
    reset_token = _get_valid_reset_token(token)
    if not reset_token:
        flash("This password reset link is invalid or has expired. Please request a new one.", "error")
        return redirect(url_for("forgot_password"))
    if request.method == "POST":
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        else:
            reset_token.user.set_password(password)
            reset_token.used_at = datetime.now(timezone.utc)
            db.session.commit()
            flash("Your password has been reset. Sign in with your new password.", "success")
            return redirect(url_for("login"))
    return render_template("reset_password.html", user_email=reset_token.user.email)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/inbox")
@login_required
def inbox():
    q = request.args.get("q", "").strip()
    query = Message.query.filter_by(recipient_id=current_user.id, is_draft=False,
                                    recipient_deleted=False, recipient_spam=False)
    if q:
        query = query.filter(db.or_(Message.subject.ilike(f"%{q}%"), Message.body.ilike(f"%{q}%")))
    messages = query.order_by(Message.sent_at.desc()).all()
    unread_count = Message.query.filter_by(recipient_id=current_user.id, is_draft=False,
        recipient_deleted=False, recipient_spam=False, read_at=None).count()
    return render_template("mailbox.html", messages=messages, folder="Inbox", unread_count=unread_count, q=q)

@app.route("/sent")
@login_required
def sent():
    messages = Message.query.filter_by(sender_id=current_user.id, is_draft=False,
        sender_deleted=False).order_by(Message.sent_at.desc()).all()
    return render_template("mailbox.html", messages=messages, folder="Sent", unread_count=0, q="")

@app.route("/drafts")
@login_required
def drafts():
    messages = Message.query.filter_by(sender_id=current_user.id, is_draft=True,
        sender_deleted=False).order_by(Message.sent_at.desc()).all()
    return render_template("mailbox.html", messages=messages, folder="Drafts", unread_count=0, q="")

@app.route("/starred")
@login_required
def starred():
    messages = Message.query.filter(
        db.or_(
            db.and_(Message.sender_id == current_user.id, Message.sender_starred.is_(True), Message.is_draft.is_(False)),
            db.and_(Message.recipient_id == current_user.id, Message.recipient_starred.is_(True), Message.is_draft.is_(False))
        )
    ).order_by(Message.sent_at.desc()).all()
    return render_template("mailbox.html", messages=messages, folder="Starred", unread_count=0, q="")

@app.route("/career")
@login_required
def career_hub():
    category = request.args.get("category", "All")
    direction = request.args.get("direction", "All")

    visible_to_user = db.or_(
        db.and_(Message.sender_id == current_user.id,
                Message.sender_deleted.is_(False), Message.sender_spam.is_(False)),
        db.and_(Message.recipient_id == current_user.id,
                Message.recipient_deleted.is_(False), Message.recipient_spam.is_(False))
    )
    query = Message.query.filter(
        visible_to_user,
        Message.is_draft.is_(False),
        Message.career_category.isnot(None)
    )

    if category in ["Job", "Internship", "Certification"]:
        query = query.filter_by(career_category=category)
    if direction == "Sent":
        query = query.filter(Message.sender_id == current_user.id)
    elif direction == "Received":
        query = query.filter(Message.recipient_id == current_user.id)

    messages = query.order_by(Message.sent_at.desc()).all()
    counts = {}
    for category_name in ["Job", "Internship", "Certification"]:
        counts[category_name] = Message.query.filter(
            visible_to_user, Message.is_draft.is_(False),
            Message.career_category == category_name
        ).count()

    return render_template("career.html", messages=messages, category=category,
                           direction=direction, counts=counts)


@app.route("/spam")
@login_required
def spam():
    messages = Message.query.filter(
        db.or_(
            db.and_(Message.recipient_id == current_user.id, Message.recipient_spam.is_(True)),
            db.and_(Message.sender_id == current_user.id, Message.sender_spam.is_(True))
        ), Message.is_draft.is_(False)
    ).order_by(Message.sent_at.desc()).all()
    return render_template("mailbox.html", messages=messages, folder="Spam", unread_count=0, q="")

@app.route("/trash")
@login_required
def trash():
    messages = Message.query.filter(
        db.or_(
            db.and_(Message.recipient_id == current_user.id, Message.recipient_deleted.is_(True)),
            db.and_(Message.sender_id == current_user.id, Message.sender_deleted.is_(True))
        )
    ).order_by(Message.sent_at.desc()).all()
    return render_template("mailbox.html", messages=messages, folder="Trash", unread_count=0, q="")

@app.route("/compose", methods=["GET", "POST"])
@login_required
def compose():
    msg = None
    draft_id = request.args.get("draft", type=int)
    if draft_id:
        msg = Message.query.filter_by(id=draft_id, sender_id=current_user.id, is_draft=True).first_or_404()
    if request.method == "POST":
        action = request.form.get("action", "send")
        recipient_email = request.form.get("to", "").strip().lower()
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "")
        label = request.form.get("label", "").strip() or None

        if msg is None:
            msg = Message(sender_id=current_user.id, recipient_id=current_user.id)
            db.session.add(msg)

        msg.subject = subject
        msg.body = body
        msg.label = label
        msg.career_category = classify_career_email(subject, body)

        upload = request.files.get("attachment")
        if upload and upload.filename:
            if not allowed_file(upload.filename):
                flash("That attachment type is not allowed.", "error")
                return render_template("compose.html", draft=msg)
            original = secure_filename(upload.filename)
            disk_name = secrets.token_hex(16) + "_" + original
            upload.save(os.path.join(app.config["UPLOAD_FOLDER"], disk_name))
            msg.attachment_name = original
            msg.attachment_disk_name = disk_name

        if action == "draft":
            msg.is_draft = True
            msg.recipient_id = current_user.id
            db.session.commit()
            flash("Draft saved.", "success")
            return redirect(url_for("drafts"))

        recipient = User.query.filter_by(email=recipient_email).first()
        if not recipient:
            flash("Recipient account not found. This demo sends mail only to registered MailWave users.", "error")
            return render_template("compose.html", draft=msg)

        msg.recipient_id = recipient.id
        msg.is_draft = False
        msg.sent_at = datetime.now(timezone.utc)
        db.session.commit()
        flash("Email sent.", "success")
        return redirect(url_for("sent"))

    return render_template("compose.html", draft=msg)

@app.route("/email/<int:message_id>")
@login_required
def view_email(message_id):
    msg = get_message_for_user(message_id)
    if msg.recipient_id == current_user.id and not msg.is_draft and current_user.read_receipts_enabled:
        if msg.read_at is None:
            msg.read_at = datetime.now(timezone.utc)
            db.session.commit()
    return render_template("view_email.html", msg=msg)

@app.route("/email/<int:message_id>/star", methods=["POST"])
@login_required
def toggle_star(message_id):
    msg = get_message_for_user(message_id)
    if msg.sender_id == current_user.id:
        msg.sender_starred = not msg.sender_starred
    else:
        msg.recipient_starred = not msg.recipient_starred
    db.session.commit()
    return redirect(request.referrer or url_for("inbox"))

@app.route("/email/<int:message_id>/trash", methods=["POST"])
@login_required
def move_to_trash(message_id):
    msg = get_message_for_user(message_id)
    if msg.sender_id == current_user.id:
        msg.sender_deleted = True
    if msg.recipient_id == current_user.id:
        msg.recipient_deleted = True
    db.session.commit()
    flash("Moved to Trash.", "success")
    return redirect(request.referrer or url_for("inbox"))

@app.route("/email/<int:message_id>/spam", methods=["POST"])
@login_required
def toggle_spam(message_id):
    msg = get_message_for_user(message_id)
    if msg.sender_id == current_user.id:
        msg.sender_spam = not msg.sender_spam
    if msg.recipient_id == current_user.id:
        msg.recipient_spam = not msg.recipient_spam
    db.session.commit()
    flash("Spam status updated.", "success")
    return redirect(request.referrer or url_for("inbox"))

@app.route("/email/<int:message_id>/unread", methods=["POST"])
@login_required
def mark_unread(message_id):
    msg = get_message_for_user(message_id)
    if msg.recipient_id == current_user.id:
        msg.read_at = None
        db.session.commit()
    return redirect(request.referrer or url_for("inbox"))

@app.route("/email/<int:message_id>/status")
@login_required
def read_status(message_id):
    msg = Message.query.filter_by(id=message_id, sender_id=current_user.id).first_or_404()
    if msg.is_draft:
        abort(404)
    return {
        "message_id": msg.id,
        "status": "Read" if msg.read_at else "Delivered",
        "read_at": msg.read_at.isoformat() if msg.read_at else None
    }

@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        current_user.read_receipts_enabled = request.form.get("read_receipts") == "on"
        db.session.commit()
        flash("Settings updated.", "success")
        return redirect(url_for("settings"))
    return render_template("settings.html")

@app.route("/attachment/<int:message_id>")
@login_required
def attachment(message_id):
    msg = get_message_for_user(message_id)
    if not msg.attachment_disk_name:
        abort(404)
    return send_from_directory(app.config["UPLOAD_FOLDER"], msg.attachment_disk_name,
                               as_attachment=True, download_name=msg.attachment_name)

@app.errorhandler(413)
def too_large(_):
    flash("Attachment is too large. Maximum size is 15 MB.", "error")
    return redirect(url_for("compose"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        # Lightweight SQLite-compatible migration for users upgrading an older MailWave DB.
        columns = {column["name"] for column in db.inspect(db.engine).get_columns("message")}
        if "career_category" not in columns:
            db.session.execute(db.text("ALTER TABLE message ADD COLUMN career_category VARCHAR(30)"))
            db.session.commit()
        # Classify existing messages once, so older mail also appears in Career Hub.
        old_messages = Message.query.filter(Message.career_category.is_(None), Message.is_draft.is_(False)).all()
        for old_message in old_messages:
            old_message.career_category = classify_career_email(old_message.subject, old_message.body)
        db.session.commit()
    app.run(debug=True)
