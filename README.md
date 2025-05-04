# Hackathon Observability - Game Ranking API

## Introdução

Este projeto foi desenvolvido durante um Hackathon focado em OpenTelemetry, com o objetivo de demonstrar a implementação de um sistema de observabilidade completo em um aplicativo de microserviços.

A aplicação consiste em uma **API de Ranking de Jogos**, onde é possível:

* Registrar usuários (nome e e-mail);
* Simular partidas entre usuários com pontuações aleatórias;
* Exibir o ranking atualizado;
* Monitorar logs, traces e métricas para observabilidade completa.

## Funcionalidades

* **Criação de usuários**: Endpoints para registro e consulta de usuários.
* **Partidas automáticas**: Geração de partidas entre jogadores registrados.
* **Rankings**: Sistema de pontuação acumulativa com armazenamento em logs para monitoramento.
* **Observabilidade**: Integração com OpenTelemetry para logs, traces e métricas.
* **Geração de tráfego e falhas**: Simula tráfego e falhas para testes em ambientes de produção.

## Arquitetura

O projeto segue o modelo de microserviços com quatro componentes principais:

### Estrutura do Projeto

```plaintext
hackathon-observability/
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── scripts/
│   │   ├── config.js
│   │   ├── globalControls.js
│   │   ├── users.js
│   │   ├── ranking.js
│   │   └── matches.js
├── users_service/
│   ├── .env
│   ├── app.py
│   ├── otel.py
│   ├── requirements.txt
│   └── Dockerfile
├── ranking_service/
│   ├── .env
│   ├── app.py
│   ├── otel.py
│   ├── requirements.txt
│   └── Dockerfile
├── matches_service/
│   ├── app.js
│   ├── otel.js
│   ├── utils.js
│   ├── package.json
│   └── Dockerfile
├── traffic_generator/
│   ├── .env
│   ├── generate_traffic.py
│   ├── otel.py
│   └── Dockerfile
├── k8s_manifests/
│   ├── users_service/
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   ├── ranking_service/
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   ├── matches_service/
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   ├── traffic_generator/
│   │   └── deployment.yaml
├── otel-collector-config.yaml
└── docker-compose.yml
```

### Descrição dos Componentes

1. **users\_service** (Python): Responsável pelo registro e consulta de usuários.
2. **matches\_service** (Node.js): Geração de partidas automáticas entre jogadores.
3. **ranking\_service** (Python): Atualização e armazenamento das pontuações no ranking.
4. **traffic\_generator** (Python): Simula tráfego para todos os serviços.

## Tecnologias Utilizadas

* **Backend**: Python (Flask), Node.js (Express)
* **Frontend**: HTML, CSS, JavaScript
* **Observabilidade**: OpenTelemetry (logs, traces, métricas)
* **Contêinerização**: Docker, Docker-Compose
* **Orquestração**: Kubernetes

## Configuração e Execução

### Requisitos

* Docker e Docker-Compose instalados.
* Kubernetes configurado (opcional).

### Passos

#### 1. Clonar o Repositório

```bash
$ git clone <url-do-repositorio>
$ cd hackathon-observability
```

#### 2. Configurar Variáveis de Ambiente

Preencha os arquivos `.env` de cada serviço com as variáveis necessárias:

```plaintext
SERVICE_NAME=<nome-do-serviço>
OTEL_EXPORTER_OTLP_ENDPOINT=<endpoint-otel>
```

#### 3. Executar com Docker Compose

```bash
$ docker-compose up --build
```

#### 4. (Opcional) Deploy no Kubernetes

```bash
$ kubectl apply -f k8s_manifests/
```

## Exemplos de Uso

* **Registrar Usuário**:

```http
POST /users
Content-Type: application/json
{
  "name": "John Doe",
  "email": "john.doe@example.com"
}
```

* **Criar Partida**:

```http
POST /matches
Content-Type: application/json
{
  "players": [1, 2],
  "score": {"player1": 10, "player2": 15}
}
```

* **Consultar Ranking**:

```http
GET /rankings
```

## Observabilidade

* **Logs**: Registram eventos importantes, erros e status das requisições.
* **Traces**: Acompanham a propagação das requisições entre serviços.
* **Métricas**: Monitora contadores, históricos e falhas simuladas.

## Contribuições

Sinta-se à vontade para abrir **Issues** e enviar **Pull Requests**.

---

**Desenvolvido para o Hackathon de OpenTelemetry.**
