from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.routers import vehicles
from app.models import CompanyModel, VehicleModel
from pydantic import BaseModel

# 1. Creamos la instancia de FastAPI una sola vez
app = FastAPI(
    title="Fleet Manager API",
    version="2.1.0"
)

# 2. Configuramos el CORS en esa única instancia (¡fundamental para el frontend!)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Permite peticiones desde cualquier origen (localhost:5500, etc.)
    allow_credentials=True,
    allow_methods=["*"],          # Permite GET, POST, PUT, DELETE
    allow_headers=["*"],          # Permite headers personalizados como x-company-id y x-api-key
)

# Crear las tablas en la base de datos
Base.metadata.create_all(bind=engine)

# Incluir los routers
app.include_router(vehicles.router)

# Esquema para crear compañía
class CompanyCreate(BaseModel):
    name: str
    api_key: str

@app.post("/companies/", tags=["Companies"])
def create_company(company: CompanyCreate, db: Session = Depends(get_db)):
    db_company = CompanyModel(name=company.name, api_key=company.api_key)
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return {"message": "Empresa creada con éxito", "company_id": db_company.id, "name": db_company.name}

@app.get("/")
def read_root():
    return {"message": "Bienvenido a Fleet Manager API con Autenticación Segura por API Key"}