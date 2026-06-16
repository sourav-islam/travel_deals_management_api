from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class TravelDeal(db.Model):
    """
    deals table model
    """


    __tablename__ = "deals"

    id = db.Column(db.Integer, primary_key=True)

    destination = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    platform = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    travel_type = db.Column(db.String(50), nullable=False)
    # Track how many times this unique resource row has been retrieved by a user
    view_count = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )
    def to_dict(self):
        """
        Convert model object to dictionary
        """


        return {
            "id": self.id,
            "destination": self.destination,
            "price": self.price,
            "platform": self.platform,
            "rating": self.rating,
            "travel_type": self.travel_type,
            "view_count": self.view_count
        }
    
class ApiMetric(db.Model):
    """
    Maintain atomic usage records tracking requests and analytics snapshots.
    """

    __tablename__ = "api_metrics"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    metric_key = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    metric_value = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )