// matches_service
require('./tracing'); // Auto-instrumentação via SDK
const express = require('express');
const app = express();
const axios = require('axios');
const cors = require('cors');

app.use(express.json());
app.use(cors());

let matches = [];

// Middleware para IPs falsos e falhas simuladas
app.use((req, res, next) => {
  const fakeIp = generateFakeIp();
  req.fakeIp = fakeIp;
  console.log(`[${new Date().toISOString()}] Requisição de IP: ${fakeIp}`);

  // Simular falha em 10% das requisições
  if (Math.random() < 0.1) {
    console.error(`[${new Date().toISOString()}] Falha simulada para IP: ${fakeIp}`);
    return res.status(500).json({ error: "Erro simulado no serviço de partidas." });
  }
  next();
});

async function getUserName(userId) {
  try {
      const response = await axios.get(`http://users_service:5000/users/${userId}`);
      return response.data.name || `Jogador ${userId}`;
  } catch (error) {
      console.error(`Erro ao buscar usuário ${userId}:`, error.message);
      return `Jogador ${userId}`;
  }
}

// Rotas
app.get('/matches', async (req, res) => {
  try {
      // Adiciona nomes aos jogadores
      const matchesWithNames = await Promise.all(matches.map(async match => {
          const playersWithNames = await Promise.all(match.players.map(async playerId => {
              return {
                  id: playerId,
                  name: await getUserName(playerId)
              };
          }));
          
          return {
              ...match,
              players: playersWithNames
          };
      }));
      
      res.json(matchesWithNames);
  } catch (error) {
      console.error('Erro ao processar partidas:', error);
      res.status(500).json({ error: "Erro ao processar partidas" });
  }
});

app.post('/matches', async (req, res) => {
  // Validação
  if (!req.body.players || !Array.isArray(req.body.players)) {
    return res.status(400).json({ error: "Players array is required" });
  }

  const match = {
    id: matches.length + 1,
    players: req.body.players.map(Number),
    score: req.body.score,
    ip: req.body.ip || req.fakeIp,
    timestamp: new Date()
  };

  matches.push(match);
  console.log(`[${new Date().toISOString()}] Nova partida (IP: ${match.ip}):`, match);

  // Envia para ranking-service (axios já instrumentado automaticamente)
  try {
    for (const [index, player] of match.players.entries()) {
      const playerKey = `player${index + 1}`;
      await axios.post('http://ranking_service:5001/rankings', {
        user_id: player,
        points: match.score[playerKey],
        ip: match.ip
      });
    }
  } catch (err) {
    console.error(`[${new Date().toISOString()}] Erro no ranking-service:`, err.message);
  }

  res.status(201).json(match);
});

// Helper
function generateFakeIp() {
  return `${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}`;
}

app.listen(5002, () => {
  console.log('Matches service (Zero Code) rodando na porta 5002');
});