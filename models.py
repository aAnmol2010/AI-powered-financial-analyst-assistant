from extensions import db
from datetime import datetime


class Holding(db.Model):
    __tablename__ = 'holdings'
    id = db.Column(db.Integer, primary_key=True)
    ticker = db.Column(db.String(16), nullable=False, unique=True, index=True)
    quantity = db.Column(db.Float, nullable=False, default=0.0)

    def __repr__(self):
        return f"<Holding {self.ticker} x {self.quantity}>"


class AnalysisHistory(db.Model):
    __tablename__ = 'analysis_history'
    id = db.Column(db.Integer, primary_key=True)        
    ticker = db.Column(db.String(16), nullable=False, index=True)
    analysis = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<AnalysisHistory {self.ticker} @ {self.created_at.isoformat()}>"