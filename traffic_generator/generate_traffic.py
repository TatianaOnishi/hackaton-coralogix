# traffic_generator
import os
import requests
import random
import time
import logging
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

USERS_SERVICE_URL = os.getenv("USERS_SERVICE_URL", "http://users_service:5000/users")
MATCHES_SERVICE_URL = os.getenv("MATCHES_SERVICE_URL", "http://matches_service:5002/matches")
RANKINGS_SERVICE_URL = os.getenv("RANKINGS_SERVICE_URL", "http://ranking_service:5001/rankings")

def generate_random_ip():
    return f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 255)}"

def make_request(method, url, json_data=None):
    try:
        response = requests.request(
            method,
            url,
            json=json_data,
            timeout=3
        )
        response.raise_for_status()
        return response
    except requests.exceptions.RequestException as e:
        logger.error(f"Request failed: {method} {url} - {str(e)}")
        raise

def get_users():
    response = make_request("GET", USERS_SERVICE_URL)
    return response.json()

def create_user():
    ip = generate_random_ip()
    user_data = {
        "name": f"User{random.randint(1000, 9999)}",
        "email": f"user{random.randint(1000, 9999)}@example.com",
        "ip": ip
    }
    
    response = make_request("POST", USERS_SERVICE_URL, user_data)
    created_user = response.json()
    created_user['ip'] = ip
    logger.info(f"Created user: {created_user['id']} - {created_user['name']}")
    return created_user

def create_match(player1_id, player2_id):
    ip = generate_random_ip()
    scores = {
        "player1": random.randint(0, 10),
        "player2": random.randint(0, 10)
    }
    match_data = {
        "players": [player1_id, player2_id],
        "score": scores,
        "ip": ip
    }
    
    try:
        response = make_request("POST", MATCHES_SERVICE_URL, match_data)
        match_result = response.json()
        logger.info(f"✅ Partida registrada (ID: {match_result['id']})")
        display_match_results(match_result, scores)
        return match_result, scores
    except requests.exceptions.RequestException:
        logger.warning("❌ Falha ao criar partida")
        display_match_results(None, scores)
        return None, scores

def display_match_results(match, scores):
    """Exibe resultados detalhados da partida"""
    if not match:
        logger.warning("Partida não criada (serviço indisponível)")
        return
    
    player1, player2 = match["players"]
    score1, score2 = scores["player1"], scores["player2"]
    winner = "Empate" if score1 == score2 else f"Player {player1 if score1 > score2 else player2} venceu"
    
    logger.info(
        f"\n📊 [IP: {match['ip']}] Partida {match.get('id', 'N/A')}:\n"
        f"   👥 Jogadores: {player1} vs {player2}\n"
        f"   🎯 Placar: {score1}-{score2}\n"
        f"   🏆 Resultado: {winner}"
    )

def update_rankings(match_data, scores):
    if not match_data:
        return
        
    for idx, player_id in enumerate(match_data["players"]):
        ranking_data = {
            "user_id": player_id,
            "points": scores[f"player{idx+1}"],
            "ip": match_data["ip"]
        }
        try:
            make_request("POST", RANKINGS_SERVICE_URL, ranking_data)
        except requests.exceptions.RequestException:
            logger.warning(f"Falha ao atualizar ranking para user {player_id}")

def wait_for_services():
    for name, url in {
        "users": USERS_SERVICE_URL,
        "matches": MATCHES_SERVICE_URL,
        "rankings": RANKINGS_SERVICE_URL
    }.items():
        logger.info(f"Esperando {name} service...")
        start_time = time.time()
        while time.time() - start_time < 60:
            try:
                if requests.get(url, timeout=2).status_code == 200:
                    break
            except requests.exceptions.RequestException:
                time.sleep(3)
        else:
            raise RuntimeError(f"{name} service não disponível após 60s")

def generate_traffic():
    logger.info("🚀 Iniciando gerador de tráfego...")
    wait_for_services()
    
    existing_users = {user["id"] for user in get_users()}
    logger.info(f"Usuários existentes: {len(existing_users)}")
    
    while True:
        current_users = {user["id"]: user for user in get_users()}
        new_users = [uid for uid in current_users if uid not in existing_users]
        
        if new_users:
            logger.info(f"Novos usuários: {new_users}")
            for new_user in new_users:
                existing_users.add(new_user)
                opponents = random.sample(list(existing_users), min(3, len(existing_users)-1))
                for opponent in opponents:
                    if opponent != new_user:
                        match, scores = create_match(new_user, opponent)
                        update_rankings(match, scores)
        else:
            if random.choice([True, False]) and len(existing_users) >= 2:
                player1, player2 = random.sample(list(existing_users), 2)
                match, scores = create_match(player1, player2)
                update_rankings(match, scores)
            else:
                user = create_user()
                existing_users.add(user["id"])
        
        time.sleep(random.uniform(1, 3))

if __name__ == "__main__":
    try:
        generate_traffic()
    except KeyboardInterrupt:
        logger.info("Interrompido pelo usuário")
    except Exception as e:
        logger.error(f"Falha: {str(e)}")
        raise