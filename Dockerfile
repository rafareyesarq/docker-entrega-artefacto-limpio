# Desde entrega-artefacto-limpio:
#   docker build -t ejemplo4 .
#   docker run -p 5050:5000 ejemplo4
#   (en macOS el puerto 5000 del host suele estar ocupado por AirPlay)

FROM python:3.12-slim AS preparacion
WORKDIR /build
COPY preparar.py .
RUN python preparar.py

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=preparacion /build/resultado ./resultado
COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]

