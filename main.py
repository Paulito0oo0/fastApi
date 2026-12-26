from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import SQLModel, Field, Session, select
from database import crear_tablas, obtener_sesion

app = FastAPI (title= "Api de taller")

class Orden(SQLModel, table=True): 
    id: int | None =Field(default=None, primary_key=True)
    equipo: str= Field(min_length=3)
    costo: float= Field(gt=0)
    estado: str= "recibido"

class NuevaOrden(SQLModel):
    equipo: str= Field(min_length=3)
    costo: float= Field(gt=0)
    estado: str= "recibido"

crear_tablas()

@app.post("/ordenes",response_model=Orden, status_code=201)
def crear_orden(datos: NuevaOrden, session: Session = Depends(obtener_sesion)):
    nueva= Orden(equipo=datos.equipo, costo= datos.costo, estado=datos.estado)
    session.add(nueva)
    session.commit()
    session.refresh(nueva)
    return nueva

@app.get("/ordenes", response_model=list[Orden])
def listar_ordenes(
    estado:str | None = None,
    session: Session = Depends(obtener_sesion),
):

    consulta= select(Orden)
    if estado is not None: 
        consulta = consulta.where(Orden.estado == estado)
    return session.exec(consulta).all()

@app.get("/ordenes/{ordenes_id}", response_model=Orden)
def ver_orden(orden_id: int, session: Session= Depends(obtener_sesion)):
    orden = session.get(Orden, orden_id)
    if orden is None: 
        raise HTTPException(status_code=404, detail="Orden no encontrada")
    return orden

@app.delete("/ordenes/{ordenes_id}", response_model=Orden)
def eliminar(orden_id : int, session: Session= Depends(obtener_sesion)):
    orden = session.get(Orden, orden_id)
    if orden is None: 
        raise HTTPException(status_code=404, detail="Orden no encontrada") 
    
    session.delete(orden)
    session.commit()
    return {"mensaje": f"Orden {orden_id} eliminada"}