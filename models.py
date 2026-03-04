from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class DesignRequest(db.Model):
    __tablename__ = 'design_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    original_image_path = db.Column(db.String(255), nullable=False)
    style_selection = db.Column(db.String(100), nullable=False)
    prompt_id = db.Column(db.String(255), nullable=True)
    generated_image_path = db.Column(db.String(255), nullable=True)
    furniture_details = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='Pending') # Pending, Processing, Completed, Failed

    def to_dict(self):
        return {
            'id': self.id,
            'original_image_path': self.original_image_path,
            'style_selection': self.style_selection,
            'furniture_details': self.furniture_details,
            'generated_image_path': self.generated_image_path,
            'created_at': self.created_at.isoformat(),
            'status': self.status
        }
