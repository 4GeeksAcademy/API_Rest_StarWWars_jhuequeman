"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, Favorite
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)


@app.route ('/users', methods=['GET', 'POST'])
def handle_hello():
    if request.method == 'POST':
        user=User()
        email = request.json.get('email')
        if email is None:
            return({"MSG":"email is required"}), 400
        user.email=email
        user.name=request.json.get('name')
        user.last_name=request.json.get('last_name')
        user.password=request.json.get('password')
        user.is_active= True

        db.session.add(user)
        db.session.commit()

        return jsonify({"MSG":"usuario creado"},user.serialize()), 201
    
    else:
        users=User.query.all()
        users = list(map(lambda user: user.serialize(), users))

        return jsonify(users), 200


@app.route('/people', methods=['GET'])
def get_peoples_all():
    peoples = People.query.all()
    peoples = list(map(lambda people: people.serialize(), peoples))

    return jsonify(peoples), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_people_id(people_id):
    people = People.query.get(people_id)

    return jsonify(people.serialize()), 200

@app.route('/planet', methods=['GET'])
def get_planets_all():
    planets = Planet.query.all()
    planets = list(map(lambda planet: planet.serialize(), planets))

    return jsonify(planets), 200

@app.route('/planet/<int:planet_id>', methods=['GET'])
def get_planet_id(planet_id):
    planet = Planet.query.get(planet_id)

    return jsonify(planet.serialize()), 200

@app.route('/users/favorites', methods=['GET'])
def get_user_favorites_all():
    favorites_user = Favorite.query.filter_by().all()
    favorites_user = list(map(lambda favorite: Favorite.serialize(favorite), favorites_user))

    return jsonify(favorites_user), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    user_id = request.json.get('user_id')
    if user_id is None:
        return jsonify({"MSG": "user_id is required"}), 400

    favorite = Favorite()
    favorite.user_id = user_id
    favorite.planet_id = planet_id

    db.session.add(favorite)
    db.session.commit()

    return jsonify(favorite.serialize()), 201

@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    people = People.query.get(people_id)
    if people is None:
        return jsonify({"MSG": "people not found"}), 404
    new_favorite = Favorite()
    new_favorite.user_id = request.json.get('user_id')
    new_favorite.people_id = people.id

    db.session.add(new_favorite)
    db.session.commit()

    return jsonify(new_favorite.serialize()), 201

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    favorite = Favorite.query.filter_by(planet_id=planet_id).first()
    if favorite is None:
        return jsonify({"MSG": "planet favorite not found"}), 404

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({"MSG": "planet favorite deleted"}), 200

@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    favorite = Favorite.query.filter_by(people_id=people_id).first()
    if favorite is None:
        return jsonify({"MSG": "people favorite not found"}), 404

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({"MSG": "people favorite deleted"}), 200


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
