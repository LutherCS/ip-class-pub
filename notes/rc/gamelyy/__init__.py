"""
GamelYY

@author: Roman Yasinovskyy
@version: 2026.11
"""

import pathlib

import dotenv
from flask import Flask
from flask_login import LoginManager
from flask_marshmallow import Marshmallow
from flask_sqlalchemy import SQLAlchemy

login_manager = LoginManager()
db = SQLAlchemy()
mm = Marshmallow()


def create_app() -> Flask:
    from .auth import auth
    from .model import load_data
    from .routes import main

    this_app = Flask(__name__)
    app_dir = pathlib.Path(__file__).parents[1]
    dotenv.load_dotenv(app_dir / pathlib.Path(".flaskenv"))
    this_app.config.from_prefixed_env()
    db_file = app_dir / pathlib.Path(f"{this_app.config['DATA_FILE']}.sqlite3")
    this_app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file}"
    db.init_app(this_app)
    login_manager.init_app(this_app)
    if not pathlib.Path(this_app.config["SQLALCHEMY_DATABASE_URI"]).exists():
        with this_app.app_context():
            db.create_all()
            load_data(f"{this_app.config['DATA_FILE']}.csv")
    this_app.register_blueprint(main)
    this_app.register_blueprint(auth)
    return this_app
