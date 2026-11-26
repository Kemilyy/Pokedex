FROM python:3.13-slim
WORKDIR /app
COPY scripts/requirements.txt ./scripts/requirements.txt
RUN pip install --no-cache-dir -r scripts/requirements.txt
COPY Script_Pokedex.sql .
COPY scripts ./scripts
CMD ["python", "scripts/importar_dados.py", "--initial-only"]
