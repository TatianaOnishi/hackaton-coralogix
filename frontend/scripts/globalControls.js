import { loadUsers } from './users.js';
import { loadMatches } from './matches.js';
import { loadRanking } from './rankings.js';

let showAllData = false;
const initialLimits = {
    users: 8,
    matches: 3,
    rankings: 13
};

export function setupGlobalControls() {
    const toggleButton = document.getElementById('toggleAllData');
    if (!toggleButton) return;

    toggleButton.addEventListener('click', () => {
        showAllData = !showAllData;
        toggleButton.textContent = showAllData ? 'Ver menos' : 'Ver mais';
        
        // Recarrega todos os dados com os limites apropriados
        loadAllData();
    });

    // Carrega os dados iniciais
    loadAllData();
}

function loadAllData() {
    // Modifica os limites antes de carregar
    window.globalDataLimits = showAllData ? {
        users: Infinity,
        matches: Infinity,
        rankings: Infinity
    } : initialLimits;
    
    // Recarrega todos os componentes
    loadUsers();
    loadMatches();
    loadRanking();
}