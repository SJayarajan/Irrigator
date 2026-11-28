import os
import requests
from flask import render_template,redirect, url_for, flash,session,abort,send_from_directory
from Irrigator import app
from Irrigator.forms import SignInForm,SignUpForm,ProfileForm
from werkzeug.security import generate_password_hash,check_password_hash
from tinydb import Query
from Irrigator.db import users,get_profile, save_profile, PROFILE_FIELDS, MAX_PROFILES,SECRET_FIELDS
User = Query()

@app.route('/')

@app.route('/home')
def home():
    return render_template('layout.html')

@app.route("/about")
def about():
    return render_template("about.html", title="About", body="About content")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignUpForm()
    if form.validate_on_submit():
        if users.contains(User.username == form.username.data):
            flash("Username already taken.", "danger")
            return render_template("signup.html", title="Sign up", form=form)

        users.insert({'username': form.username.data,
                      'password_hash': generate_password_hash(form.password.data)})
        flash("Account created. Please sign in.", "success")
        return redirect(url_for("login"))
    return render_template("signup.html", title="Sign up", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = SignInForm()
    if form.validate_on_submit():
        user = users.get(User.username == form.username.data)
        if user is None:
            flash("No account found. Please sign up.", "warning")
            return redirect(url_for("signup"))

        if check_password_hash(user["password_hash"], form.password.data):
            session.clear()
            session["user"] = user["username"]
            flash(f"Signed in as {user['username']}", "success")
            return redirect(url_for("home"))
        flash("Wrong password.", "danger")
    return render_template("login.html", title="Login", form=form)

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))

ESP32_URL = os.environ.get("ESP32_URL", "http://127.0.0.1:5001")
ESP32_API_KEY = os.environ.get("ESP32_API_KEY", "change-me")

def push_to_esp32(payload):
    try:
        r = requests.post(f"{ESP32_URL}/config", json=payload,
                          headers={"X-API-Key": ESP32_API_KEY}, timeout=5)
        r.raise_for_status()
        return True, "Sent to ESP32."
    except requests.RequestException as e:
        return False, f"ESP32 not reachable: {e}"


@app.route("/profile/<int:n>", methods=["GET", "POST"])
def profile(n):
        if "user" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        if not 1 <= n <= MAX_PROFILES:
            abort(404)
        old = get_profile(n)

        form = ProfileForm(data={**PROFILE_FIELDS, **(old or {})})
        if form.validate_on_submit():
            data = {k: getattr(form, k).data for k in PROFILE_FIELDS}

            for s in SECRET_FIELDS:  # blank box = keep the saved secret
                if old and not data[s]:
                   data[s] = old.get(s, "")


            save_profile(n, data)  # step 1: everything goes into TinyDB
            flash(f"Profile {n} saved.", "success")
            if form.send.data:  # step 2: only if the second button was pressed
                ok, msg = push_to_esp32({"profile_no": n, **data})
                flash(msg, "success" if ok else "danger")
            return redirect(url_for("profile", n=n))
        return render_template("profile.html", title=f"Profile {n}", form=form, n=n)


@app.route("/manual")
def manual():
    if "user" not in session:
        flash("Please sign in first.", "warning")
        return redirect(url_for("login"))
    prof = get_profile(1) or PROFILE_FIELDS
    return render_template("manual.html", title="Manual Controls", secs=prof["man_pump_on_time"])

@app.route("/pump/<action>", methods=["POST"])
def pump(action):
    if "user" not in session:
        return redirect(url_for("login"))
    if action not in ("on", "off"):
        abort(404)
    payload = {"action": action}
    if action == "on":
        secs = (get_profile(1) or PROFILE_FIELDS)["man_pump_on_time"]
        if secs < 1:
            flash("Manual pump time is 0. Set it in ESP 32 Configuration.", "warning")
            return redirect(url_for("manual"))
        payload["seconds"] = secs
    try:
        r = requests.post(f"{ESP32_URL}/valve", json=payload,
                          headers={"X-API-Key": ESP32_API_KEY}, timeout=5)
        r.raise_for_status()
        flash("Pump ON sent." if action == "on" else "Pump OFF sent.", "success")
    except requests.RequestException as e:
        flash(f"ESP32 not reachable: {e}", "danger")
    return redirect(url_for("manual"))


@app.route("/help")
def help_page():
    return send_from_directory(os.path.join(app.root_path, "static"),
                               "Irrigator_Help.pdf", mimetype="application/pdf")