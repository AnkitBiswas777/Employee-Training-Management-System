import os
import json
from dotenv import load_dotenv
load_dotenv()
from datetime import datetime, date
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, abort
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash


# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

app = Flask(__name__)

secret_key = os.getenv("SECRET_KEY")

if not secret_key:
    raise RuntimeError(
        "SECRET_KEY is missing. Please set it in your environment."
    )

app.config["SECRET_KEY"] = secret_key

database_url = os.getenv("DATABASE_URL", "sqlite:///etms_local.db")

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql://", 1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================================================
# DATABASE MODELS
# =========================================================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(20), nullable=False, default="employee")
    department = db.Column(db.String(100), default="General")
    job_title = db.Column(db.String(100), default="Employee")

    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    category = db.Column(
        db.String(100),
        default="Professional Development"
    )
    description = db.Column(db.Text, nullable=False)
    duration = db.Column(db.String(60), default="2 hours")
    level = db.Column(db.String(40), default="Beginner")
    instructor = db.Column(
        db.String(120),
        default="Learning & Development Team"
    )
    status = db.Column(db.String(30), default="Published")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)

    progress = db.Column(db.Integer, default=0)
    status = db.Column(db.String(30), default="Assigned")

    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    employee = db.relationship("User", backref="enrollments")
    course = db.relationship("Course", backref="enrollments")

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "course_id",
            name="unique_enrollment"
        ),
    )


class SurveyResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)

    name = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    tenure = db.Column(db.String(40), nullable=False)
    programmes_attended = db.Column(db.String(40), nullable=False)
    preferred_mode = db.Column(db.String(60), nullable=False)
    discovery_method = db.Column(db.String(60), nullable=False)

    enrolment_ease = db.Column(db.Integer, nullable=False)
    progress_tracking = db.Column(db.Integer, nullable=False)
    job_relevance = db.Column(db.Integer, nullable=False)
    performance_impact = db.Column(db.Integer, nullable=False)

    challenge = db.Column(db.String(120), nullable=False)
    useful_features = db.Column(db.Text, nullable=False, default="[]")
    other_feature = db.Column(db.String(180), default="")

    satisfaction = db.Column(db.Integer, nullable=False)
    suggestions = db.Column(db.Text, default="")

    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)


class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# =========================================================
# USER AND AUTHENTICATION HELPERS
# =========================================================

def current_user():
    uid = session.get("user_id")
    return db.session.get(User, uid) if uid else None


@app.context_processor
def inject_globals():
    return {
        "current_user": current_user(),
        "today": date.today()
    }


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))

        return fn(*args, **kwargs)

    return wrapper


def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = current_user()

            if not user:
                return redirect(url_for("login"))

            if not user.active or user.role not in roles:
                abort(403)

            return fn(*args, **kwargs)

        return wrapper

    return decorator


# =========================================================
# HOME AND AUTHENTICATION ROUTES
# =========================================================

@app.route("/")
def index():
    if current_user():
        return redirect(url_for("dashboard"))

    return render_template("landing.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(
            email=email,
            active=True
        ).first()

        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.id

            flash(
                f"Welcome back, {user.name.split()[0]}!",
                "success"
            )

            return redirect(url_for("dashboard"))

        flash(
            "We couldn't sign you in with those details. "
            "Please check and try again.",
            "danger"
        )

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")

    return redirect(url_for("index"))


# =========================================================
# MAIN DASHBOARD ROUTING
# =========================================================


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()

    # Head Administrator dashboard
    if user.role == "head_admin":
        return redirect(url_for("head_admin_dashboard"))

    # Regular Administrator dashboard
    if user.role == "admin":
        users = User.query.filter_by(role="employee").count()
        courses = Course.query.count()
        enrollments = Enrollment.query.count()
        completed = Enrollment.query.filter_by(status="Completed").count()

        recent = Enrollment.query.order_by(
            Enrollment.enrolled_at.desc()
        ).limit(6).all()

        return render_template(
            "admin_dashboard.html",
            users=users,
            courses=courses,
            enrollments=enrollments,
            completed=completed,
            recent=recent
        )

    # Employee dashboard
    enrollments = Enrollment.query.filter_by(
        user_id=user.id
    ).order_by(Enrollment.enrolled_at.desc()).all()

    total = len(enrollments)
    completed = sum(
        1 for e in enrollments if e.status == "Completed"
    )

    average = (
        round(sum(e.progress for e in enrollments) / total)
        if total else 0
    )

    announcements = Announcement.query.order_by(
        Announcement.created_at.desc()
    ).limit(4).all()

    return render_template(
        "employee_dashboard.html",
        enrollments=enrollments,
        total=total,
        completed=completed,
        average=average,
        announcements=announcements
    )


# Head Administrator dashboard
@app.route("/head-admin")
@roles_required("head_admin")
def head_admin_dashboard():

    total_users = User.query.filter(
        User.role.in_(["admin", "employee"])
    ).count()

    admin_count = User.query.filter_by(role="admin").count()

    employee_count = User.query.filter_by(role="employee").count()

    active_users = User.query.filter(
        User.active.is_(True),
        User.role.in_(["admin", "employee"])
    ).count()

    courses = Course.query.count()
    enrollments = Enrollment.query.count()

    completed = Enrollment.query.filter_by(
        status="Completed"
    ).count()

    recent = Enrollment.query.order_by(
        Enrollment.enrolled_at.desc()
    ).limit(8).all()

    return render_template(
        "head_admin_dashboard.html",
        total_users=total_users,
        admin_count=admin_count,
        employee_count=employee_count,
        active_users=active_users,
        courses=courses,
        enrollments=enrollments,
        completed=completed,
        recent=recent
    )


# =========================================================
# TRAINING PROGRAMMES
# =========================================================

@app.route("/courses")
@login_required
def courses():

    all_courses = Course.query.order_by(
        Course.created_at.desc()
    ).all()

    enrolled_ids = {
        e.course_id
        for e in Enrollment.query.filter_by(
            user_id=current_user().id
        ).all()
    }

    return render_template(
        "courses.html",
        courses=all_courses,
        enrolled_ids=enrolled_ids
    )


@app.route("/courses/new", methods=["GET", "POST"])
@roles_required("admin", "head_admin")
def new_course():

    if request.method == "POST":

        course = Course(
            title=request.form["title"].strip(),
            category=request.form.get(
                "category",
                "Professional Development"
            ),
            description=request.form["description"].strip(),
            duration=request.form.get("duration", "2 hours"),
            level=request.form.get("level", "Beginner"),
            instructor=request.form.get(
                "instructor",
                "Learning & Development Team"
            ),
            status=request.form.get("status", "Published")
        )

        db.session.add(course)
        db.session.commit()

        flash(
            "Training programme created successfully.",
            "success"
        )

        return redirect(url_for("courses"))

    return render_template(
        "course_form.html",
        course=None
    )


@app.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@roles_required("admin", "head_admin")
def edit_course(course_id):

    course = Course.query.get_or_404(course_id)

    if request.method == "POST":

        fields = [
            "title",
            "category",
            "description",
            "duration",
            "level",
            "instructor",
            "status"
        ]

        for field in fields:
            value = request.form.get(field)

            if value is not None:
                setattr(course, field, value.strip())

        db.session.commit()

        flash(
            "Training programme updated.",
            "success"
        )

        return redirect(url_for("courses"))

    return render_template(
        "course_form.html",
        course=course
    )


@app.route("/courses/<int:course_id>/enroll", methods=["POST"])
@login_required
def enroll(course_id):

    course = Course.query.get_or_404(course_id)
    user_id = current_user().id

    existing = Enrollment.query.filter_by(
        user_id=user_id,
        course_id=course.id
    ).first()

    if existing:
        flash(
            "You are already enrolled in this programme.",
            "info"
        )
    else:
        db.session.add(
            Enrollment(
                user_id=user_id,
                course_id=course.id
            )
        )

        db.session.commit()

        flash(
            "You have been enrolled. Your learning journey starts now!",
            "success"
        )

    return redirect(url_for("courses"))


# =========================================================
# EMPLOYEE LEARNING
# =========================================================

@app.route("/my-learning")
@login_required
def my_learning():

    enrollments = Enrollment.query.filter_by(
        user_id=current_user().id
    ).order_by(
        Enrollment.enrolled_at.desc()
    ).all()

    return render_template(
        "my_learning.html",
        enrollments=enrollments
    )


# =========================================================
# TRAINING ASSIGNMENTS
# =========================================================

@app.route("/enrollments")
@roles_required("admin", "head_admin")
def enrollments():

    records = Enrollment.query.order_by(
        Enrollment.enrolled_at.desc()
    ).all()

    employees = User.query.filter_by(
        role="employee",
        active=True
    ).order_by(
        User.name
    ).all()

    courses = Course.query.order_by(
        Course.title
    ).all()

    return render_template(
        "enrollments.html",
        records=records,
        employees=employees,
        courses=courses
    )


@app.route("/enrollments/assign", methods=["POST"])
@roles_required("admin", "head_admin")
def assign_training():

    user_id = request.form.get("user_id", type=int)
    course_id = request.form.get("course_id", type=int)

    employee = db.session.get(User, user_id) if user_id else None
    course = db.session.get(Course, course_id) if course_id else None

    if not employee or employee.role != "employee" or not employee.active:
        flash("Choose a valid active employee.", "warning")

    elif not course:
        flash("Choose a valid training programme.", "warning")

    elif Enrollment.query.filter_by(
        user_id=user_id,
        course_id=course_id
    ).first():

        flash(
            "That employee is already assigned to this programme.",
            "info"
        )

    else:
        db.session.add(
            Enrollment(
                user_id=user_id,
                course_id=course_id
            )
        )

        db.session.commit()

        flash(
            "Training assigned successfully.",
            "success"
        )

    return redirect(url_for("enrollments"))


@app.route(
    "/enrollments/<int:enrollment_id>/progress",
    methods=["POST"]
)
@login_required
def update_progress(enrollment_id):

    record = Enrollment.query.get_or_404(enrollment_id)
    user = current_user()

    # Employees can update only their own progress.
    # Administrators and Head Administrators can update all records.
    if (
        user.role not in ["admin", "head_admin"]
        and record.user_id != user.id
    ):
        abort(403)

    progress = max(
        0,
        min(100, request.form.get("progress", 0, type=int))
    )

    record.progress = progress

    if progress == 100:
        record.status = "Completed"
        record.completed_at = datetime.utcnow()
    else:
        record.status = (
            "In Progress" if progress > 0 else "Assigned"
        )
        record.completed_at = None

    db.session.commit()

    flash(
        "Learning progress has been updated.",
        "success"
    )

    return redirect(
        request.referrer or url_for("my_learning")
    )


# =========================================================
# PEOPLE AND TEAM MANAGEMENT
# =========================================================

@app.route("/team")
@roles_required("admin", "head_admin")
def team():

    if current_user().role == "head_admin":
        people = User.query.order_by(
            User.created_at.desc()
        ).all()
    else:
        people = User.query.filter_by(
            role="employee"
        ).order_by(
            User.created_at.desc()
        ).all()

    return render_template(
        "team.html",
        people=people
    )


@app.route("/team/new", methods=["GET", "POST"])
@roles_required("admin", "head_admin")
def new_employee():

    if request.method == "POST":

        email = request.form["email"].strip().lower()

        if User.query.filter_by(email=email).first():

            flash(
                "An account with that email already exists.",
                "danger"
            )

        else:

            # Regular administrators can create employees only.
            # Head Administrators can create employees or administrators.
            if current_user().role == "head_admin":
                requested_role = request.form.get(
                    "role",
                    "employee"
                )
                if requested_role not in ["employee", "admin"]:
                    requested_role = "employee"
            else:
                requested_role = "employee"

            user = User(
                name=request.form["name"].strip(),
                email=email,
                role=requested_role,
                department=request.form.get(
                    "department",
                    "General"
                ),
                job_title=request.form.get(
                    "job_title",
                    "Employee"
                )
            )

            user.set_password(request.form["password"])

            db.session.add(user)
            db.session.commit()

            flash(
                "User account created successfully.",
                "success"
            )

            return redirect(url_for("team"))

    return render_template("employee_form.html")


@app.route("/team/<int:user_id>/toggle", methods=["POST"])
@roles_required("admin", "head_admin")
def toggle_user(user_id):

    person = User.query.get_or_404(user_id)
    actor = current_user()

    if person.id == actor.id:

        flash(
            "You cannot deactivate your own account.",
            "warning"
        )

    elif person.role == "head_admin":

        flash(
            "A Head Administrator account cannot be changed here.",
            "warning"
        )

    elif actor.role == "admin" and person.role != "employee":

        flash(
            "Administrators can manage employee accounts only.",
            "warning"
        )

    else:

        person.active = not person.active
        db.session.commit()

        flash(
            "Account status updated successfully.",
            "success"
        )

    return redirect(url_for("team"))


# =========================================================
# ANNOUNCEMENTS
# =========================================================

@app.route("/announcements", methods=["GET", "POST"])
@login_required
def announcements():

    if request.method == "POST":

        if current_user().role not in ["admin", "head_admin"]:
            abort(403)

        title = request.form["title"].strip()
        body = request.form["body"].strip()

        if not title or not body:
            flash(
                "Please provide both a title and announcement.",
                "warning"
            )
        else:
            item = Announcement(
                title=title,
                body=body
            )

            db.session.add(item)
            db.session.commit()

            flash(
                "Announcement published.",
                "success"
            )

        return redirect(url_for("announcements"))

    items = Announcement.query.order_by(
        Announcement.created_at.desc()
    ).all()

    return render_template(
        "announcements.html",
        announcements=items
    )


# =========================================================
# EMPLOYEE FEEDBACK
# =========================================================

@app.route("/feedback", methods=["GET", "POST"])
@login_required
def feedback():

    user = current_user()

    if request.method == "POST":

        def rating(field):
            return max(
                1,
                min(5, request.form.get(field, 3, type=int))
            )

        response = SurveyResponse(
            user_id=user.id,

            name=request.form.get(
                "name",
                user.name
            ).strip(),

            department=request.form.get(
                "department",
                user.department
            ).strip(),

            tenure=request.form.get(
                "tenure",
                "Less than 1 year"
            ),

            programmes_attended=request.form.get(
                "programmes_attended",
                "None"
            ),

            preferred_mode=request.form.get(
                "preferred_mode",
                "Blended"
            ),

            discovery_method=request.form.get(
                "discovery_method",
                "Training management system"
            ),

            enrolment_ease=rating("enrolment_ease"),
            progress_tracking=rating("progress_tracking"),
            job_relevance=rating("job_relevance"),
            performance_impact=rating("performance_impact"),

            challenge=request.form.get(
                "challenge",
                "No problems"
            ),

            useful_features=json.dumps(
                request.form.getlist("useful_features")
            ),

            other_feature=request.form.get(
                "other_feature",
                ""
            ).strip(),

            satisfaction=rating("satisfaction"),

            suggestions=request.form.get(
                "suggestions",
                ""
            ).strip()
        )

        db.session.add(response)
        db.session.commit()

        flash(
            "Thank you. Your training experience and suggestions "
            "have been recorded.",
            "success"
        )

        return redirect(url_for("dashboard"))

    return render_template(
        "feedback.html",
        user=user
    )


@app.route("/feedback/results")
@roles_required("admin", "head_admin")
def feedback_results():

    responses = SurveyResponse.query.order_by(
        SurveyResponse.submitted_at.desc()
    ).all()

    count = len(responses)

    average_satisfaction = (
        round(
            sum(r.satisfaction for r in responses) / count,
            1
        )
        if count else 0
    )

    average_relevance = (
        round(
            sum(r.job_relevance for r in responses) / count,
            1
        )
        if count else 0
    )

    return render_template(
        "feedback_results.html",
        responses=responses,
        count=count,
        average_satisfaction=average_satisfaction,
        average_relevance=average_relevance,
        json_loads=json.loads
    )


# =========================================================
# USER PROFILE AND PASSWORD MANAGEMENT
# =========================================================

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    user = current_user()

    if request.method == "POST":

        action = request.form.get("action")

        if action == "details":

            user.name = request.form["name"].strip()

            user.department = request.form.get(
                "department",
                user.department
            ).strip()

            user.job_title = request.form.get(
                "job_title",
                user.job_title
            ).strip()

            db.session.commit()

            flash(
                "Your profile has been updated.",
                "success"
            )

        elif action == "password":

            current_password = request.form.get(
                "current_password",
                ""
            )

            new_password = request.form.get(
                "new_password",
                ""
            )

            confirm_password = request.form.get(
                "confirm_password",
                ""
            )

            if not user.check_password(current_password):

                flash(
                    "Your current password is incorrect.",
                    "danger"
                )

            elif len(new_password) < 8:

                flash(
                    "Choose a password with at least 8 characters.",
                    "warning"
                )

            elif new_password != confirm_password:

                flash(
                    "The new passwords do not match.",
                    "warning"
                )

            else:

                user.set_password(new_password)
                db.session.commit()

                flash(
                    "Your password has been changed successfully.",
                    "success"
                )

        return redirect(url_for("profile"))

    return render_template(
        "profile.html",
        user=user
    )


# =========================================================
# ERROR HANDLERS
# =========================================================

@app.errorhandler(403)
def forbidden(error):

    return render_template(
        "error.html",
        code=403,
        message="You don't have permission to view this page."
    ), 403


@app.errorhandler(404)
def not_found(error):

    return render_template(
        "error.html",
        code=404,
        message="We couldn't find the page you're looking for."
    ), 404


# =========================================================
# INITIAL SAMPLE DATA
# =========================================================

def seed_data():

    admin_email = os.getenv(
        "ADMIN_EMAIL",
        "admin@company.com"
    )

    if not User.query.filter_by(email=admin_email).first():

        admin = User(
            name=os.getenv(
                "ADMIN_NAME",
                "System Administrator"
            ),

            email=admin_email,
            role="admin",
            department="Human Resources",
            job_title="HR Administrator"
        )

        admin_password = os.getenv("ADMIN_PASSWORD")

        if not admin_password:
            raise RuntimeError(
                "ADMIN_PASSWORD is missing. Please set it in your environment."
            )

        admin.set_password(admin_password)

        db.session.add(admin)

    if Course.query.count() == 0:

        samples = [

            Course(
                title="Workplace Communication",
                category="Soft Skills",
                description=(
                    "Build confidence in everyday workplace "
                    "conversations, active listening, clear writing "
                    "and constructive feedback. This practical "
                    "programme helps teams collaborate with "
                    "greater understanding."
                ),
                duration="3 hours",
                level="Beginner",
                instructor="People Development Team"
            ),

            Course(
                title="Leadership Essentials",
                category="Leadership",
                description=(
                    "Explore the habits of effective leaders: "
                    "setting direction, supporting colleagues, "
                    "making thoughtful decisions and creating "
                    "an environment where people can do their "
                    "best work."
                ),
                duration="5 hours",
                level="Intermediate",
                instructor="Leadership Academy"
            ),

            Course(
                title="Data Privacy & Cybersecurity",
                category="Compliance",
                description=(
                    "Learn how to handle company and customer "
                    "information responsibly, recognize common "
                    "security risks and follow safer digital "
                    "working practices."
                ),
                duration="2 hours",
                level="Beginner",
                instructor="IT Security Team"
            ),

            Course(
                title="Project Management Foundations",
                category="Professional Skills",
                description=(
                    "Understand project goals, milestones, "
                    "responsibilities, risk planning and progress "
                    "updates so that work moves forward in a "
                    "structured and transparent way."
                ),
                duration="4 hours",
                level="Intermediate",
                instructor="Operations Excellence"
            )

        ]

        db.session.add_all(samples)

    if Announcement.query.count() == 0:

        db.session.add(
            Announcement(
                title="Welcome to your learning hub",
                body=(
                    "Your development matters. Explore the available "
                    "programmes, choose a skill you would like to "
                    "strengthen and take the next step at your own pace."
                )
            )
        )

    db.session.commit()


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

with app.app_context():

    db.create_all()
    seed_data()


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=False
    )