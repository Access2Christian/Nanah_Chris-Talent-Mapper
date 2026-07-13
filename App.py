import os
from flask import Flask, render_template, request, url_for, flash, redirect # type: ignore
from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user # type: ignore
from werkzeug.security import generate_password_hash, check_password_hash # type: ignore

# TUTOR'S NOTE: We initialize our Flask application here. 
# This 'app' object is the heart of our project.
app = Flask(__name__)

# --- SYSTEM CONFIGURATION ---
# TUTOR'S NOTE: The Secret Key protects our session cookies from being tampered with.
app.config['SECRET_KEY'] = 'Chris_ventures_pro_99_nanah'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///Chris_ventures.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# TUTOR'S NOTE: Initialize the Database (SQLAlchemy) and the Login Manager.
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- DATABASE SCHEMA (The Blueprint) ---

class User(UserMixin, db.Model):
    """TUTOR'S NOTE: This class defines what our 'User' table looks like in the SQL database."""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100))
    course = db.Column(db.String(100))
    skills = db.Column(db.String(200))
    location = db.Column(db.String(100))
    biography = db.Column(db.Text)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- BACKEND INTELLIGENCE: THE ML-HEURISTIC ---

def predict_location_ml(name):
    """
    TUTOR'S NOTE: This is a Heuristic Classification model. 
    In Machine Learning, we extract 'Features' from raw data.
    Here, we use name length and character weights to classify a user's 'Origin'.
    """
    regions = [
        "Lagos Tech Hub (SW)", "Abuja Innovation Center (NC)", 
        "Port Harcourt Data Lab (SS)", "Enugu Silicon Valley (SE)", "Kano Enterprise Zone (NW)"
    ]
    
    # Feature Extraction: We calculate a numerical 'score' for the name string
    feature_score = sum(ord(c) for c in name) + len(name)
    
    # Classification: Mapping the score to one of our 5 clusters
    prediction_index = feature_score % len(regions)
    return regions[prediction_index]

# --- DATA SEEDING ---

def seed_database():
    """TUTOR'S NOTE: This ensures our directory isn't empty when the app starts."""
    if User.query.first() is None:
        initial_learners = [
            ("pius@nanah_chris.com", "Pius", "Python Backend", "API Development, Logic"),
            ("mohamed@nanah_chris.com", "Mohamed", "Data Analysis", "PowerBI, Pandas"),
            ("francis@nanah_chris.com", "Francis", "Cyber Security", "Pentesting, Linux")
        ]
        for email, name, course, skills in initial_learners:
            loc = predict_location_ml(name)
            bio = f"Automated analysis: {name} is a high-potential talent specializing in {course}."
            user = User(
                email=email, name=name, course=course, skills=skills, 
                location=loc, biography=bio,
                password=generate_password_hash("password123")
            )
            db.session.add(user)
        db.session.commit()

# --- APP ROUTES (The Navigation Logic) ---

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        if User.query.filter_by(email=email).first():
            flash("Registration Error: Email already verified in system.", "error")
            return redirect(url_for('register'))
        
        new_user = User(email=email, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('setup_profile'))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('profile'))
        flash("Access Denied: Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/setup_profile", methods=["GET", "POST"])
@login_required
def setup_profile():
    if request.method == "POST":
        current_user.name = request.form.get("name")
        current_user.course = request.form.get("course")
        current_user.skills = request.form.get("skills")
        
        # TUTOR'S NOTE: Here we apply our 'ML' prediction for the location!
        current_user.location = predict_location_ml(current_user.name)
        
        current_user.biography = (f"The system has analyzed {current_user.name} and mapped their "
                                  f"competencies to the {current_user.location} network.")
        db.session.commit()
        return redirect(url_for('profile'))
    return render_template("setup_profile.html")

@app.route('/profile')
def profile():
    users = User.query.filter(User.name.isnot(None)).all()
    return render_template("profile.html", students=users)

@app.route('/student/<int:user_id>')
def student_detail(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('student.html', student=user)

@app.route('/services')
def services():
    modules = ["Logic Foundations", "Database Architecture", "Predictive Backend Logic", "Secure Deployment"]
    return render_template("services.html", modules=modules)

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/contact')
def contact():
    return render_template("contact.html")

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_database()
    app.run(debug=True)