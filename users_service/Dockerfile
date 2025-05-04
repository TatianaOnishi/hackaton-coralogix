FROM python:3.9-slim

# Define o diretório de trabalho
WORKDIR /app

# Copia o arquivo de dependências
COPY requirements.txt requirements.txt

# Instala as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação
COPY . .

# Copiar o arquivo .env
COPY .env .env

# Expõe a porta que a aplicação irá rodar
EXPOSE 5000

# Define o comando a ser executado
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]

