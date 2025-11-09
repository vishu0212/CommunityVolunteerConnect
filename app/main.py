from flask import Flask
from routes.auth_routes import auth
from routes.volunteer_routes import volunteer
from routes.organization_routes import organization
from routes.opportunity_routes import opportunity
from routes.home_routes import home
from db import get_db_connection

app = Flask(__name__)
app.secret_key = "vishnu_secure_key"

# ✅ Register Blueprints
app.register_blueprint(home)
app.register_blueprint(auth, url_prefix='/auth')
app.register_blueprint(volunteer, url_prefix='/volunteer')
app.register_blueprint(organization, url_prefix='/organization')
app.register_blueprint(opportunity, url_prefix="/opportunity")


if __name__ == '__main__':
    app.run(debug=True)
