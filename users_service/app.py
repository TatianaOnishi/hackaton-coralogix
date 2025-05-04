# users_service
from flask import Flask, request, jsonify
from otel import configure_otel
import requests
import logging
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app = configure_otel(app)

users = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"}
]

@app.route("/users", methods=["GET"])
def get_users():
    app.logger.info("Listando todos os usuários")
    return jsonify(users)

@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = next((u for u in users if u["id"] == user_id), None)
    if user:
        return jsonify(user)
    return jsonify({"error": "User not found"}), 404

@app.route("/users", methods=["POST"])
def create_user():
    user_data = request.get_json()
    new_user = {
        "id": len(users) + 1,
        "name": user_data.get("name"),
        "email": user_data.get("email")
    }
    users.append(new_user)
    app.logger.info(f"Novo usuário criado: {new_user}")
    matches_service_url = os.getenv("MATCHES_SERVICE_URL", "http://matches_service:5002/matches")
    try:
        response = requests.post(
            matches_service_url,
            json={
                "players": [new_user["id"]],
                "score": {"player1": 0, "player2": 0},
                "ip": request.remote_addr or "127.0.0.1"
            }
        )
        app.logger.info(f"Partida criada para usuário {new_user['id']}")
    except Exception as e:
        app.logger.error(f"Erro ao criar partida: {str(e)}")

    return jsonify(new_user), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)