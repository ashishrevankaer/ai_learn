# app.py
import json
import os
import re
from difflib import SequenceMatcher
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, QuizResponse, Course
from utils import build_features, predict_top3_and_strengths
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))

# ensure DB created (Flask 3.x compatible)
with app.app_context():
    db.create_all()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        if User.query.filter_by(email=email).first():
            return "Email already registered", 400
        u = User(name=name, email=email, password_hash=generate_password_hash(password))
        db.session.add(u)
        db.session.commit()
        login_user(u)
        return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        u = User.query.filter_by(email=email).first()
        if u and check_password_hash(u.password_hash, password):
            login_user(u)
            return redirect(url_for("dashboard"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    last = QuizResponse.query.filter_by(user_id=current_user.id).order_by(QuizResponse.id.desc()).first()
    recs = None
    strengths = None
    if last:
        try:
            recs = json.loads(last.recommended)
        except:
            recs = None
        try:
            strengths = json.loads(last.strengths)
        except:
            strengths = None
    return render_template("dashboard.html", recs=recs, strengths=strengths)

@app.route("/quiz", methods=["GET","POST"])
@login_required
def quiz():
    if request.method == "POST":
        payload = request.json
        if not payload:
            return jsonify({"error":"No JSON payload received"}), 400
        features_df = build_features(payload)
        out = predict_top3_and_strengths(features_df)
        top3 = out['top3']
        strengths = out['strengths']

        qr = QuizResponse(user_id=current_user.id, answers=json.dumps(payload), strengths=json.dumps(strengths), recommended=json.dumps(top3))
        db.session.add(qr)
        db.session.commit()
        return jsonify({"ok":1, "top3": top3, "strengths": strengths})
    # GET -> render quiz
    return render_template("quiz.html")

# Accept path to allow slashes in domain names like "UI/UX Design"
def normalize_text(s: str):
    if s is None:
        return ""
    s = s.lower().strip()
    # replace slashes, dashes, underscores with spaces
    s = re.sub(r"[\/\-\_]+", " ", s)
    # remove any characters that are not letters, numbers or spaces
    s = re.sub(r"[^a-z0-9\s]", "", s)
    # collapse multiple spaces
    s = re.sub(r"\s+", " ", s).strip()
    return s

def token_set(s: str):
    """Return a set of tokens for comparison (sorted tokens not needed)."""
    return set(normalize_text(s).split())

def fuzzy_ratio(a: str, b: str):
    return SequenceMatcher(None, a, b).ratio()

# ---------------------------------------
# improved roadmap route
# ---------------------------------------
@app.route("/roadmap/<path:domain>")
def roadmap(domain):
    # domain from URL (URL-decoded)
    requested_raw = domain
    requested_norm = normalize_text(requested_raw)
    requested_tokens = token_set(requested_raw)

    # Try exact DB lookup first (case-sensitive exact)
    course = Course.query.filter_by(domain=domain).first()
    if course:
        return render_template("roadmap.html", c=course.to_dict())

    # Try case-insensitive exact match
    course = Course.query.filter(Course.domain.ilike(domain)).first()
    if course:
        return render_template("roadmap.html", c=course.to_dict())

    # Load all course domains and compute best match by token overlap and fuzzy ratio
    courses = Course.query.all()
    best = None
    best_score = -1.0

    for c in courses:
        db_domain = c.domain or ""
        db_norm = normalize_text(db_domain)
        db_tokens = token_set(db_domain)

        # token overlap score (0..1)
        if requested_tokens and db_tokens:
            inter = len(requested_tokens.intersection(db_tokens))
            union = len(requested_tokens.union(db_tokens))
            token_score = inter / union if union > 0 else 0.0
        else:
            token_score = 0.0

        # fuzzy similarity score (0..1)
        fuzzy = fuzzy_ratio(requested_norm, db_norm)

        # combined score: weight token overlap higher (0.7) + fuzzy (0.3)
        score = 0.7 * token_score + 0.3 * fuzzy

        # If token sets are identical, short-circuit pick immediately
        if token_score == 1.0:
            best = c
            best_score = 1.0
            break

        if score > best_score:
            best_score = score
            best = c

    # threshold: only accept best match if reasonably similar
    THRESHOLD = 0.35  # tune if needed (0.0 permissive, 0.6 strict)
    if best and best_score >= THRESHOLD:
        return render_template("roadmap.html", c=best.to_dict())

    # No suitable match — provide suggestions (list of domain strings)
    suggestions = [c.domain for c in Course.query.order_by(Course.domain).all()]
    return render_template("roadmap.html", c=None, requested_domain=domain, suggestions=suggestions)

@app.route("/results")
@login_required
def results():
    last = QuizResponse.query.filter_by(user_id=current_user.id).order_by(QuizResponse.id.desc()).first()
    if not last:
        return redirect(url_for("quiz"))
    recs = json.loads(last.recommended) if last.recommended else []
    strengths = json.loads(last.strengths) if last.strengths else {}
    return render_template("results.html", recs=recs, strengths=strengths)

# Admin utility to list saved model labels (optional)
@app.route("/admin/labels")
def admin_labels():
    import joblib
    le_path = os.path.join("saved_models","label_encoder.pkl")
    if not os.path.exists(le_path):
        return jsonify({"error":"label encoder not found"}), 404
    le = joblib.load(le_path)
    return jsonify({"labels": le.classes_.tolist()})

if __name__ == "__main__":
    app.run(debug=True)
