import os
import logging
from flask import Flask, render_template, jsonify
from flask_cors import CORS
from config import Config
from database.connection import db_manager
from database.mock_graph import mock_graph
from seed import seed_database

# Blueprints
from routes.dashboard import dashboard_bp
from routes.people import people_bp
from routes.jobs import jobs_bp
from routes.recommendations import recommendations_bp
from routes.network import network_bp
from routes.compare import compare_bp

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SkillSphere.App")

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)

    # Initialize Seed Data if Mock Engine is empty
    if mock_graph.count_nodes() == 0:
        logger.info("Initializing baseline dataset...")
        seed_database()

    # Register Blueprints
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(people_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(network_bp)
    app.register_blueprint(compare_bp)


    @app.context_processor
    def inject_global_vars():
        return {
            "app_name": "SkillSphere",
            "is_mock_mode": db_manager.is_mock_mode()
        }

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("404.html", message="The page or resource you requested could not be found."), 404

    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error occurred: {error}")
        return render_template("404.html", message="An unexpected graph engine error occurred. Please try again."), 500

    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=(Config.FLASK_ENV == "development"))
