
import { API_URLS } from './config.js';

const matchesList = document.getElementById('matchesList');

async function fetchMatches() {
    try {
        const response = await fetch(API_URLS.matches);
        if (!response.ok) {
            throw new Error(`Erro HTTP: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('Erro ao buscar partidas:', error);
        return null;
    }
}

async function loadMatches() {
    const matches = await fetchMatches();
    if (!matches) {
        matchesList.innerHTML = '<p>Erro ao carregar partidas. Verifique se o serviço está rodando.</p>';
        return;
    }

    if (matches.length === 0) {
        matchesList.innerHTML = '<p>Nenhuma partida registrada ainda.</p>';
        return;
    }

    const limit = window.globalDataLimits?.matches || 3;
    const isCompact = window.globalDataLimits?.matches !== Infinity;
    
    matchesList.innerHTML = matches.slice(0, limit).reverse().map(match => {
        const players = match.players || [];
        const score = match.score || {};
        const player1Score = score.player1 || 0;
        const player2Score = score.player2 || 0;
        
        // Obter informações dos jogadores
        const player1 = players[0] || { id: 1, name: 'Jogador 1' };
        const player2 = players[1] || { id: 2, name: 'Jogador 2' };
        
        const winnerIndex = player1Score > player2Score ? 0 : 
                          (player2Score > player1Score ? 1 : -1);
        
        return `
            <div class="match-card ${isCompact ? 'compact' : ''}">
                <div class="match-header">
                    <span class="match-id">Partida #${match.id}</span>
                    <span class="match-date">${new Date(match.timestamp).toLocaleString()}</span>
                </div>
                <div class="match-content">
                    <div class="players-container">
                        <div class="player ${winnerIndex === 0 ? 'winner' : ''}">
                            <div class="player-name">${player1.name}</div>
                            <div class="player-id">ID: ${player1.id}</div>
                        </div>
                        <span class="vs">vs</span>
                        <div class="player ${winnerIndex === 1 ? 'winner' : ''}">
                            <div class="player-name">${player2.name}</div>
                            <div class="player-id">ID: ${player2.id}</div>
                        </div>
                    </div>
                    <div class="score-container">
                        <span class="score">${player1Score} - ${player2Score}</span>
                    </div>
                    <div class="result">
                        ${winnerIndex === -1 ? 'Empate' : `Vencedor: ${winnerIndex === 0 ? player1.name : player2.name}`}
                    </div>
                </div>
            </div>`;
    }).join('');

    if (matches.length > limit && isCompact) {
        matchesList.innerHTML += '<p class="more-items"></p>';
    }
}

setInterval(loadMatches, 5000);
loadMatches();
export { loadMatches };