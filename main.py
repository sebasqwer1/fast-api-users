from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector

app = FastAPI()

app = FastAPI(
    title="Mi API de Usuarios Fast Api",
    description="API para consultar y gestionar usuarios en la base de datos.",
    version="1.0.0"
)

# Configuración de la base de datos
db_config = {
    "user": "db_waefpjhjwybz",
    "password": "D2ToZyS8OrVSjOvswVvFYXDz",
    "host": "up-de-fra1-mysql-1.db.run-on-seenode.com",
    "port": 11550,
    "database": "db_waefpjhjwybz"
}

class Usuario(BaseModel):
    id: int | None = None
    nombre: str
    edad: int
    profesion: str
    estado: str | None = "A"

class UsuarioCreate(BaseModel):
    nombre: str
    edad: int
    profesion: str
    estado: str | None = "A"

@app.get("/usuarios", response_model=list[Usuario], tags=["Usuarios"], summary="Listar usuarios", description="Obtiene todos los usuarios registrados en la base de datos.")
def get_usuarios():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Usuario")
    usuarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return usuarios

@app.post("/usuarios", response_model=Usuario, tags=["Usuarios"], summary="Crear usuario", description="Crea un nuevo usuario en la base de datos.")
def create_usuario(usuario: UsuarioCreate):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Usuario (nombre, edad, profesion, estado) VALUES (%s, %s, %s, %s)",
        (usuario.nombre, usuario.edad, usuario.profesion, usuario.estado)
    )
    conn.commit()
    usuario_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return Usuario(id=usuario_id, **usuario.dict())

@app.get("/usuarios/{usuario_id}", response_model=Usuario, tags=["Usuarios"], summary="Consultar usuario por ID", description="Obtiene la información de un usuario específico por su ID.")
def get_usuario(usuario_id: int):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Usuario WHERE id = %s", (usuario_id,))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    if usuario:
        return usuario
    else:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

@app.put("/usuarios/{usuario_id}", response_model=Usuario, tags=["Usuarios"], summary="Actualizar usuario", description="Actualiza los datos de un usuario existente.")
def update_usuario(usuario_id: int, usuario: UsuarioCreate):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Usuario SET nombre=%s, edad=%s, profesion=%s, estado=%s WHERE id=%s",
        (usuario.nombre, usuario.edad, usuario.profesion, usuario.estado, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return Usuario(id=usuario_id, **usuario.dict())

@app.delete("/usuarios/{usuario_id}", tags=["Usuarios"], summary="Eliminar usuario", description="Elimina un usuario de la base de datos.")
def delete_usuario(usuario_id: int):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Usuario WHERE id = %s", (usuario_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Usuario eliminado"}