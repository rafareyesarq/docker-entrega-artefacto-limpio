import os
import json
from datetime import datetime

os.makedirs("resultado", exist_ok=True)

datos = {
    "mensaje": "Este archivo se creó durante docker build",
    "generado": datetime.now().isoformat()
}

with open("resultado/info.json", "w") as f:
    json.dump(datos, f, ensure_ascii=False, indent=2)

print("Archivo resultado/info.json creado")