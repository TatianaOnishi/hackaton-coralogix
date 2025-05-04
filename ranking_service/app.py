# ranking_service
from flask import Flask, request, jsonify, g
from otel import configure_otel
import random
import logging
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app = configure_otel(app)

rankings = {}
USERS_SERVICE_URL = "http://users_service:5000/users"

def generate_fake_ip():
    return f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 255)}"

@app.before_request
def before_request():
    g.fake_ip = generate_fake_ip()
    app.logger.info(f"Requisição recebida - IP: {g.fake_ip}")

@app.route("/rankings", methods=["GET"])
def get_rankings():
    try:
        users_response = requests.get(USERS_SERVICE_URL)
        if not users_response.ok:
            raise Exception("Falha ao buscar usuários")
        
        users = users_response.json()
        user_map = {user['id']: user['name'] for user in users}
        
        # Cria o ranking com nomes
        detailed_rankings = []
        for user_id, points in rankings.items():
            detailed_rankings.append({
                "user_id": user_id,
                "name": user_map.get(user_id, f"Usuário {user_id}"),
                "points": points
            })
        
        detailed_rankings.sort(key=lambda x: x['points'], reverse=True)
        
        return jsonify(detailed_rankings)
        
    except Exception as e:
        app.logger.error(f"Erro ao processar ranking: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route("/rankings", methods=["POST"])
def update_ranking():
    try:
        data = request.get_json()
        user_id = data.get("user_id")
        points = data.get("points", 0)
        ip = data.get("ip", g.fake_ip)

        if not user_id:
            return jsonify({"error": "user_id is required"}), 400

        rankings[user_id] = rankings.get(user_id, 0) + points
        app.logger.info(f"Ranking atualizado - IP: {ip} | User: {user_id} | Pontos: {points}")

        return jsonify({
            "user_id": user_id,
            "points": rankings[user_id],
            "status": "updated"
        }), 200

    except Exception as e:
        app.logger.error(f"Erro ao processar ranking: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)