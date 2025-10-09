FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias principales
RUN pip install --no-cache-dir \
    streamlit==1.28.0 \
    pandas==2.1.3 \
    numpy==1.26.0 \
    scikit-learn==1.3.2 \
    matplotlib==3.8.0 \
    seaborn==0.13.0

# Copiar el resto del código
COPY . .

# Exponer puerto para Streamlit
EXPOSE 8501

# Comando por defecto
CMD ["streamlit", "run", "frontend/app.py", "--server.port=8501", "--server.address=0.0.0.0"]