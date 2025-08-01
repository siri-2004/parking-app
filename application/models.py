from .database import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(), unique=True, nullable=False)
    email = db.Column(db.String(),unique = True, nullable=False)
    password = db.Column(db.String(), nullable=False)
    type = db.Column(db.String(), default='general')
    parking_spots = db.relationship('Parking_spot', backref='user', cascade='all, delete-orphan')
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'type': self.type,
            'parking_spots': [spot.to_dict() for spot in self.parking_spots]
        }

class Parking_lot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    primary_loc = db.Column(db.String(), nullable=False)
    price = db.Column(db.Float(), nullable=False)
    address = db.Column(db.String(), nullable=False)
    pincode = db.Column(db.String(), nullable=False)
    max_spots = db.Column(db.Integer, nullable=False)
    parking_spots = db.relationship('Parking_spot', backref = 'parking_lot', cascade='all, delete-orphan')
    def to_dict(self):
        return {
            'id': self.id,
            'primary_loc': self.primary_loc,
            'price': self.price,
            'address': self.address,
            'pincode': self.pincode,
            'max_spots': self.max_spots,
            'parking_spots': [spot.to_dict() for spot in self.parking_spots]
        }

class Parking_spot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    status = db.Column(db.String(), default='available')
    occupied_at = db.Column(db.DateTime, nullable=True)
    released_at = db.Column(db.DateTime, nullable=True)
    def to_dict(self):
        return {
            'id': self.id,
            'lot_id': self.lot_id,
            'user_id': self.user_id,
            'status': self.status
        }
    
class Parking_history(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    action = db.Column(db.String(), nullable=False)  # 'occupied' or 'released'
    timestamp = db.Column(db.DateTime, nullable=False)
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'lot_id': self.lot_id,
            'spot_id': self.spot_id,
            'action': self.action,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M')
        }
