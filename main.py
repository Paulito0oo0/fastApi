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

class Refaccion(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(min_length=3)
    stock: int = Field(ge=0)
    precio: float= Field(gt=0)


class NuevaRefaccion(SQLModel):
    nombre: str = Field(min_length=3)
    stock: int = Field(ge=0)
    precio: float = Field(gt=0)
crear_tablas()

class ActualizarOrden(SQLModel):
    equipo: str | None = Field(default=None, min_length=3)
    costo: float | None = Field(default=None, gt=0)
    estado: str | None = None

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

@app.patch("/orders/{orden_id}", response_model=Orden)
def actualizar_orden(
    orden_id: int, 
    datos: ActualizarOrden,
    session: Session= Depends(obtener_sesion),
):
    orden = session.get(Orden, orden_id)
    if orden is None:
        raise HTTPException(status_code=404, detail="Orden no encontrada")

    if datos.equipo is not None: 
        orden.equipo = datos.equipo
    if datos.costo is not None: 
        orden.costo = datos.costo
    if datos.estado is not None:
        orden.estado = datos.estado

    session.add(orden)
    session.commit()
    session.refresh(orden)
    return orden 

@app.post("/refacciones", response_model=Refaccion, status_code=201)
def crear_refaccion(
    datos: NuevaRefaccion,
    session: Session = Depends(obtener_sesion)
):
    nueva = Refaccion(
        nombre= datos.nombre,
        stock=datos.stock,
        precio=datos.precio,
    )
    session.add(nueva)
    session.commit()
    session.refresh(nueva)
    return nueva

@app.get("/refacciones", response_model=list[Refaccion])
def listar_refacciones(session: Session = Depends(obtener_sesion)):
    return session.exec(select(Refaccion)).all()

@app.patch("/refacciones/{refaccion_id}/descontar", response_model=Refaccion)
def descontar(
    refaccion_id: int,
    session: Session = Depends(obtener_sesion),
):
    refaccion = session.get(Refaccion, refaccion_id)
    if refaccion is None:
        raise HTTPException(status_code=404, detail="Refaccion no encontrada")

    if refaccion.stock <= 0:
        raise HTTPException(status_code=400, detail="Sin stock disponible")

    refaccion.stock -= 1
    session.add(refaccion)
    session.commit()
    session.refresh(refaccion)
    return refaccion