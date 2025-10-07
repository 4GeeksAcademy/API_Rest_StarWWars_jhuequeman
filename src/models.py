from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Table, Column, String, Boolean, DateTime, Float, Integer, BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
import datetime

db = SQLAlchemy()

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(String(30))
    last_name: Mapped[str] = mapped_column(String(30))
    subscription_date: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    
    def serialize(self):
        return{
            "id":self.id,
            "email":self.email,
            "name":self.name,
            "last_name":self.last_name,
            "subscription_date":self.subscription_date,
            "is_active":self.is_active

        
            # do not serialize the password, its a security breach
        }


class People(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    gender: Mapped[str] = mapped_column(String(20))
    height: Mapped[float] = mapped_column(Float)
    eye_color: Mapped[str] = mapped_column(String(50))
    hair_color: Mapped[str] = mapped_column(String(50)) 

    def serialize(self):
        return{
            "id":self.id,
            "name":self.name,
            "gender":self.gender,
            "height":self.height,
            "eye_color":self.eye_color,
            "hair_color":self.hair_color
        }
    
    
class Planet(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    diameter: Mapped[int] = mapped_column(Integer)
    climate: Mapped[str] = mapped_column(String(50))
    terrain: Mapped[str] = mapped_column(String(50))
    population: Mapped[int] = mapped_column(BigInteger)

    def serialize(self):
        return{
            "id":self.id,
            "name":self.name,
            "diameter":self.diameter,
            "climate":self.climate,
            "terrain":self.terrain,
            "popilation":self.population
        }
    

class Favorite(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    planet_id: Mapped[int] = mapped_column(ForeignKey("planet.id"), nullable=True)
    people_id: Mapped[int] = mapped_column(ForeignKey("people.id"), nullable=True)
    user = db.relationship('User', backref='favorites')
    planet = db.relationship('Planet', backref='favorites')
    people = db.relationship('People', backref='favorites')

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "planet_id": self.planet_id,
            "people_id": self.people_id
        }    
        