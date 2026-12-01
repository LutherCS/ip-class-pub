"""
GamelYY authentication

@author: Roman Yasinovskyy
@version: 2026.12
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from gamelyy import db, login_manager
from gamelyy.forms import LoginForm, SignupForm
from gamelyy.model import User

auth = Blueprint("auth", __name__, url_prefix="/")


@auth.route("/signup", methods=["get", "post"])
def signup():
    signup_form = SignupForm()
    if not signup_form.validate_on_submit():
        flash("Check the form")
        return render_template("signup.jinja", signup_form=signup_form)
    user = db.session.query(User).filter_by(username=signup_form.username.data).first()
    if user:
        flash("User already exists", "error")
        return redirect(url_for("auth.login"))
    new_user = User()
    new_user.username = signup_form.username.data
    new_user.email = signup_form.email.data
    new_user.password = generate_password_hash(signup_form.password.data)
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for("auth.login"))


@auth.route("/login", methods=["GET", "POST"])
def login():
    login_form = LoginForm(request.form)
    if not login_form.validate_on_submit():
        return render_template("login.jinja", login_form=login_form)
    user = db.session.query(User).filter_by(username=login_form.username.data).first()
    if not (user and check_password_hash(user.password, login_form.password.data)):
        flash("Please check your login details and try again.")
        return redirect(url_for("auth.login"))
    login_user(user)
    flash(f"Welcome, {user.username}")
    return redirect(url_for("main.index"))


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.index"))


@login_manager.user_loader
def load_user(user_id):
    return db.session.query(User).filter_by(username=user_id).first()
