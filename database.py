from sqlmodel import SQLModel, Session, create_engine

URL_BD ="sqlite:///taller.db"
engine = create_engine(URL_BD, connect_args={"check_same_thread": False})



def crear_tablas():
    SQLModel.metadata.create_all(engine)

def obtener_sesion():
    with Session(engine) as session:
        yield session