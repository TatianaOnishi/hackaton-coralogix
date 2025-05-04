import { API_URLS } from './config.js';

// Função para carregar usuários
export async function loadUsers() {
    const usersList = document.getElementById('usersList');
    usersList.innerHTML = '<p class="loading">Carregando usuários...</p>';
    
    try {
        const response = await fetch(API_URLS.users);
        if (!response.ok) throw new Error(`Erro HTTP: ${response.status}`);
        
        const users = await response.json();
        const limit = window.globalDataLimits?.users || 5;
        
        usersList.innerHTML = `
            <table>
                <thead>
                    <tr><th>ID</th><th>Nome</th><th>Email</th></tr>
                </thead>
                <tbody>
                    ${users.slice(0, limit).map(user => `
                        <tr>
                            <td>${user.id}</td>
                            <td>${user.name}</td>
                            <td>${user.email}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
            ${users.length > limit && window.globalDataLimits?.users !== Infinity ? 
                '<p class="more-items"></p>' : ''}
        `;
    } catch (error) {
        console.error('Erro ao carregar usuários:', error);
        usersList.innerHTML = `<p class="error">${error.message}</p>`;
    }
}

// Função para criar um novo usuário
export async function createUser(name, email) {
    console.log('Criando usuário:', name, email);
    const usersList = document.getElementById('usersList');
    try {
        const response = await fetch(API_URLS.users, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name, email }),
        });

        if (!response.ok) throw new Error('Erro ao criar o usuário.');

        // Recarregar a lista de usuários após criar o novo usuário
        loadUsers();

    } catch (error) {
        console.error(error);
        usersList.innerHTML = '<p>Erro ao criar usuário.</p>';
    }
}

// Adicionar evento de submit no formulário de criação de usuário
const userForm = document.getElementById('userForm');
if (userForm) {
    userForm.addEventListener('submit', (event) => {
        event.preventDefault();

        const name = document.getElementById('name').value;
        const email = document.getElementById('email').value;

        if (name && email) {
            createUser(name, email);
        } else {
            alert("Por favor, preencha todos os campos.");
        }
    });
}
