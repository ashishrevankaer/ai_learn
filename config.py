# config.py
import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "supersecretkey123")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///" + os.path.join(basedir, "app.db"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MODEL_PATH = os.path.join(basedir, "saved_models", "xgb_model.json")
    PREPROCESS_PATH = os.path.join(basedir, "saved_models", "preprocess.pkl")
    LABEL_ENCODER_PATH = os.path.join(basedir, "saved_models", "label_encoder.pkl")
