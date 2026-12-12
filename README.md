# entrega-artefacto-limpio

> Generar algo durante el build en una etapa y llevar a la imagen final **solo el resultado**.

## El problema de negocio

Una empresa genera durante el build información que su aplicación necesita (configuración precalculada, reportes, *assets*). Hoy la imagen de producción incluye también los scripts y las herramientas que generan esos archivos, que nadie usa en ejecución y que amplían lo que un atacante podría aprovechar.

**Lo que está en juego:** imágenes más pesadas, herramientas internas expuestas en producción y artefactos que mezclan "cómo se construye" con "qué se ejecuta".

**La decisión de arquitectura:** **separar la fábrica del producto.** El proceso de construcción se queda en una etapa y a producción solo se entrega el resultado.

## ¿Qué hace?

En la primera etapa, `preparar.py` genera un archivo `resultado/info.json` con un mensaje y la fecha del build. En la segunda, una app Flask lee ese JSON y lo muestra en el navegador. La herramienta que generó el archivo **no llega a la imagen final**.

```
entrega-artefacto-limpio/
├── Dockerfile
├── preparar.py       # Se ejecuta durante el build (etapa 1)
├── app.py            # App Flask que lee el resultado (etapa 2)
└── requirements.txt
```

## Cómo ejecutarlo

```bash
docker build -t ejemplo4 .
docker run --rm -p 5050:5000 ejemplo4
```

Abre http://localhost:5050:

> **Este archivo se creó durante docker build**
> Generado el: 2026-12-12T22:31:12

> En macOS el puerto 5000 suele estar ocupado por el Receptor AirPlay; por eso publicamos el 5050 del host hacia el 5000 del contenedor.

## El Dockerfile, etapa por etapa

```dockerfile
# Etapa 1: preparación
FROM python:3.12-slim AS preparacion
WORKDIR /build
COPY preparar.py .
RUN python preparar.py                      # Genera /build/resultado/info.json

# Etapa 2: imagen final
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=preparacion /build/resultado ./resultado   # Solo el resultado
COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
```

- **`AS preparacion`** le da nombre a la etapa.
- **Cada `FROM` empieza una imagen nueva y limpia.** Nada de la etapa anterior pasa a la siguiente salvo lo que copies de forma explícita.
- **`COPY --from=preparacion`** trae solo la carpeta `resultado`. `preparar.py` y `/build` no existen en la imagen final:

```bash
docker run --rm ejemplo4 find /app -type f
```

```
/app/app.py
/app/requirements.txt
/app/resultado/info.json
```

## La mirada del arquitecto

**Separar el proceso de construcción del producto final.** En este ejemplo la etapa de preparación solo genera un JSON, pero el mismo patrón se usa para:

- Compilar código (Go, Java, C) y llevar solo el binario.
- Generar el *bundle* de un frontend (React, Angular) y servirlo con nginx.
- Ejecutar tests como requisito para que la imagen exista.
- Compilar dependencias nativas sin llevar los compiladores a producción.

| Decisión | Ganas | Pierdes |
|---|---|---|
| Multi-etapa | Imagen final pequeña y sin herramientas de build | Un Dockerfile más largo |
| Una sola etapa | Simplicidad | Herramientas, código fuente y archivos temporales en producción |
| Generar artefactos fuera de Docker (en el CI) | Builds de imagen más rápidos | La construcción depende del entorno del CI y es menos reproducible |

> **Detalle a observar:** la fecha del JSON es la del **build**, no la de la ejecución. Si reinicias el contenedor, la fecha no cambia. La imagen captura un momento: es **inmutable**.

## Para practicar

1. Comprueba que `preparar.py` no está en la imagen final: `docker run --rm ejemplo4 ls /app`.
2. Construye solo la primera etapa: `docker build --target preparacion -t ej4-prep .` y explora su contenido.
3. Reconstruye la imagen dos veces sin cambiar nada. ¿Cambia la fecha? ¿Por qué? (Pista: caché de capas). Prueba con `--no-cache`.
4. Lleva el patrón más lejos: haz que la primera etapa instale `build-essential` y compile algo. Compara el tamaño con el de [imagen-base-corporativa](https://github.com/rafareyesarq/docker-imagen-base-corporativa).
5. Pregunta de arquitectura: ¿qué cosas de tu proyecto actual se generan durante el build (assets, código, documentación, binarios)? ¿Cuáles deberían quedar fuera de la imagen de producción?
