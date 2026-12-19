import os
import requests
from flask import render_template,redirect, url_for, flash,session,abort,send_from_directory,request
from Irrigator import app
from Irrigator.forms import SignInForm,SignUpForm,ProfileForm
from werkzeug.security import generate_password_hash,check_password_hash
from tinydb import Query
from Irrigator.db import users,get_profile, save_profile, PROFILE_FIELDS, MAX_PROFILES,SECRET_FIELDS,add_history,history_page,clear_all_history
User = Query()
from functools import wraps

#FUNCTION FOR SIGN IN REQUIRED
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper

#ROUTE FOR INDEX AND HOME ROUTES
@app.route('/')
@app.route('/home')
def home():
    return render_template('layout.html')

#ROUTE FOR ABOUT PAGE
@app.route("/about")
def about():
    return render_template("about.html", title="About this App", body="About content")

#ROUTE FOR SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignUpForm()
    if form.validate_on_submit():
        if users.contains(User.username == form.username.data):
            flash("Username already taken.", "danger")
            return render_template("signup.html", title="Sign up", form=form)

        users.insert({'username': form.username.data,
                      'password_hash': generate_password_hash(form.password.data)})
        flash("Account created. Please Sign In.", "success")
        return redirect(url_for("login"))
    return render_template("signup.html", title="Sign up", form=form)

#LOGIN ROUTE
@app.route("/login", methods=["GET", "POST"])
def login():
    form = SignInForm()
    if form.validate_on_submit():
        user = users.get(User.username == form.username.data)
        if user is None:
            flash("No Account found. Please Sign Up.", "warning")
            return redirect(url_for("signup"))

        if check_password_hash(user["password_hash"], form.password.data):
            session.clear()
            session["user"] = user["username"]
            flash(f"Signed in as {user['username']}", "success")
            return redirect(url_for("home"))
        flash("Wrong password.", "danger")
    return render_template("login.html", title="Login", form=form)

#ROUTE FOR LOG OUT
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))

ESP32_URL = os.environ.get("ESP32_URL", "http://127.0.0.1:5001")
ESP32_API_KEY = os.environ.get("ESP32_API_KEY", "change-me")

#FUNCTION TO PUSH TO ESP32
def push_to_esp32(payload):
    try:
        r = requests.post(f"{ESP32_URL}/config", json=payload,
                          headers={"X-API-Key": ESP32_API_KEY}, timeout=5)
        r.raise_for_status()
        return True, "Sent to ESP32."
    except requests.RequestException as e:
        app.logger.warning("ESP32 error: %s", e)
        return False, "ESP32 not Reachable....Check Wifi Connection..."

#PROFILE ROUTE
@app.route("/profile/<int:n>", methods=["GET", "POST"])
@login_required
def profile(n):
        if not 1 <= n <= MAX_PROFILES:
            abort(404)
        old = get_profile(n)

        form = ProfileForm(data={**PROFILE_FIELDS, **(old or {})})
        if form.validate_on_submit():
            data = {k: getattr(form, k).data for k in PROFILE_FIELDS}

            for s in SECRET_FIELDS:  # blank box = keep the saved secret
                if old and not data[s]:
                   data[s] = old.get(s, "")

            save_profile(n, data)
            add_history("Profile saved")
            flash(f"Profile:  {n} saved.", "success")
            if form.send.data:
                ok, msg = push_to_esp32({"Profile_no": n, **data})
                add_history("Profile sent successfully to ESP32" if ok else "Profile send FAILED (ESP32 not reachable)")
                flash(msg, "success" if ok else "danger")
            return redirect(url_for("profile", n=n))
        return render_template("profile.html", title=f"Profile {n}", form=form, n=n)

#MANUAL ROUTE
@app.route("/manual")
@login_required
def manual():
    if "user" not in session:
        flash("Please sign in first.", "warning")
        return redirect(url_for("login"))
    prof = get_profile(1) or PROFILE_FIELDS
    return render_template("manual.html", title="Manual Controls", secs=prof["man_pump_on_time"])

@app.route("/pump/<action>", methods=["POST"])
@login_required
def pump(action):
    if "user" not in session:
        return redirect(url_for("login"))
    if action not in ("on", "off"):
        abort(404)
    payload = {"action": action}
    if action == "on":
        secs = (get_profile(1) or PROFILE_FIELDS)["man_pump_on_time"]
        if secs < 1:
            flash("Manual Pump time is 0. Set it in ESP 32 Configuration.", "warning")
            return redirect(url_for("manual"))
        payload["seconds"] = secs
    try:
        r = requests.post(f"{ESP32_URL}/valve", json=payload,
                          headers={"X-API-Key": ESP32_API_KEY}, timeout=5)
        r.raise_for_status()
        flash("Pump ON sent." if action == "on" else "Pump OFF sent.", "success")
        add_history(f"Pump {action.upper()} sent")
    except requests.RequestException as e:
        flash(f"ESP32 not Reachable..Check the Wifi Connection...", "danger")
        app.logger.warning("ESP32 error: %s", e)
        add_history(f"Pump {action.upper()} FAILED (ESP32 not reachable)")
    return redirect(url_for("manual"))

#HELP ROUTE
@app.route("/help")
def help_page():
    return send_from_directory(os.path.join(app.root_path, "static\help"),
                               "Irrigator_Help.pdf", mimetype="application/pdf")
#HISTORY
@app.route("/history")
@login_required
def history_view():
    page = request.args.get("page", 1, type=int)
    rows, page, pages = history_page(page)
    return render_template("history.html", title="History", rows=rows, page=page, pages=pages)
@app.route('/history/clear', methods=['POST'])
@login_required
def clear_history_all():
    clear_all_history()
    flash('History cleared.', 'success')
    return redirect(url_for('history_view'))
