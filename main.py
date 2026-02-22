from fastapi import FastAPI
from routes.r2 import router as r2_router

app = FastAPI(
    title="R2 FastAPI Example",
    description="Este es un ejemplo de una aplicación FastAPI que utiliza R2 para el almacenamiento de archivos.",
    version="1.0.0",
)

# Incluye las rutas de R2
app.include_router(r2_router)


@app.get("/")
async def root():
    return {"message": "Welcome to the R2 FastAPI Example!"}
