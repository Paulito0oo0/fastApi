from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI (title= "Api de taller")
ordenes = [
    {"id": 1, "equipo": "iPhone 12", "estado": "en_reparacion", "costo": 1500},
    {"id": 2, "equipo": "Samsung A54", "estado": "listo", "costo": 950},
    {"id": 3, "equipo": "Motorola G54", "estado": "en_reparacion", "costo": 700},
]

@app.get("/ordenes")
def listar_ordenes(estado: str | None = None):
    if estado is None:
        return {"total": len(ordenes), "datos":ordenes}

    filtradas = []
    for orden in ordenes:
        if orden["estado"] == estado:
            filtradas.append(orden)

    return{"total": len(filtradas), "datos": filtradas}

@app.get("/ordenes/{orden_id}")
def ver_orden (orden_id: int):
    for orden in ordenes:
        if orden["id"]== orden_id:
            return orden

    raise HTTPException(status_code=404, detail="Orden no encontrada")

@app.get("/buscar")
def buscar_nom(texto: str):
    busc = []  
    for orden in ordenes:
        if texto.lower() in orden["equipo"].lower():
            busc.append(orden)
    return {"total": len(busc), "datos": busc}

class NuevaOrden(BaseModel):
    equipo: str = Field(min_length=3)
    costo: float = Field(gt= 0)
    estado: str ="recibido"

@app.post("/orden, status_code=201")
def crear_orden(datos: NuevaOrden):
    nueva ={
        "id": len(ordenes) + 1,
        "equipo": datos.equipo,
        "estado": datos.estado,
        "costo": datos.costo,
    }

    ordenes.append(nueva)
    return nueva