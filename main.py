from fastapi import FastAPI

app = FastAPI()

@app.get("/")

async def root():
  return{"hola desde Fast API"}
estudiantes ={
  1: {"name": "Juanito", "carrera":"Ing de software"},
  2: {"name": "Pedrito", "carrera":"Diseño grafico"},
  3: {"name": "Lucia", "carrera":"Mecanica"},
  4: {"name": "Mariela", "carrera":"Derecho"},
}

@app.get("/estudiantes/{id}")

def get_item(id:int):
  item = estudiantes.get(id)
  if item is None:
    return{"error": "Item no encontrado"}
  return item