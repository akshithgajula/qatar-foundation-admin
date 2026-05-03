from flask import Flask
from config import Config
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # 🔐 Session config (important for login/remember me)
    app.config["SESSION_PERMANENT"] = False
    app.config["SESSION_TYPE"] = "filesystem"

    # Import models (important for DB creation)
    from models import Admin, Opportunity

    # Import and register blueprints
    from routes.auth import auth_bp
    from routes.opportunities import opp_bp

    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(opp_bp, url_prefix="/api")

    # Create DB tables
    with app.app_context():
        db.create_all()

    return app


# Flask-Login user loader
@login_manager.user_loader
def load_user(user_id):
    from models import Admin
    return Admin.query.get(int(user_id))


app = create_app()

@app.route("/")
def home():
    return "Flask Backend Running Successfully"

if __name__ == "__main__":
    app.run(debug=True)
