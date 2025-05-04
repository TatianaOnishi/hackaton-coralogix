import { API_URLS } from './config.js';

export async function loadRanking() {
    const rankingList = document.getElementById('rankingList');
    rankingList.innerHTML = '<p class="loading">Carregando ranking...</p>';

    try {
        // Buscando os rankings do microserviço
        const response = await fetch(API_URLS.rankings);
        if (!response.ok) {
            throw new Error('Erro ao buscar rankings');
        }

        const rankings = await response.json();
        console.log('Rankings recebidos:', rankings);

        // Ordenar por pontos (caso necessário)
        const rankedUsers = rankings.sort((a, b) => b.points - a.points);
        const limit = window.globalDataLimits?.rankings || 10;

        // Renderizar tabela
        rankingList.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>Posição</th>
                        <th>ID</th>
                        <th>Nome</th>
                        <th>Pontos</th>
                    </tr>
                </thead>
                <tbody>  
                    ${rankedUsers.slice(0, limit).map((user, index) => `
                        <tr>
                            <td>${index + 1}</td>
                            <td>${user.user_id}</td>
                            <td>${user.name}</td>
                            <td>${user.points}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        console.error('Erro ao carregar ranking:', error);
        rankingList.innerHTML = `<p class="error">Erro ao carregar ranking: ${error.message}</p>`;
    }
}
