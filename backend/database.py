"""
Database configuration and initialization for TC-Max
"""
from flask_sqlalchemy import SQLAlchemy

# Create the database instance
db = SQLAlchemy()

def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    return db
