import unicodedata
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import VehicleModel, CompanyModel
from app.schemas import VehicleCreate, VehicleResponse, VehicleUpdate, VehicleUpdateResponse
from app.auth import verify_company_api_key

router = APIRouter(
    prefix="/vehicles",
    tags=["Vehicles"]
)

# Función para calcular el estado de mantenimiento
def get_maintenance_status(kilometers: int, next_maintenance: int) -> str:
    if kilometers >= next_maintenance:
        return "VENCIDO"
    elif kilometers >= (next_maintenance - 2000): # Margen de alerta próximo
        return "PRÓXIMO"
    else:
        return "AL DÍA"

# Función auxiliar para limpiar tildes y pasar a minúsculas
def normalize_text(text: str) -> str:
    if not text:
        return ""
    nfkd_form = unicodedata.normalize('NFD', text)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()

@router.post("/", response_model=VehicleResponse, status_code=201)
def create_vehicle(
    vehicle: VehicleCreate,
    db: Session = Depends(get_db),
    company: CompanyModel = Depends(verify_company_api_key)
):
    db_vehicle = VehicleModel(
        **vehicle.model_dump(),
        company_id=company.id
    )
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    
    response_data = db_vehicle.__dict__
    response_data["status"] = get_maintenance_status(db_vehicle.kilometers, db_vehicle.next_maintenance)
    return response_data

@router.get("/", response_model=List[VehicleResponse])
def list_vehicles(
    search: Optional[str] = None,          # Ej: "camion reparto"
    v_type: Optional[str] = None,          # Ej: "camion"
    status_filter: Optional[str] = None,   # Ej: "proximo", "aldia", "vencido"
    db: Session = Depends(get_db),
    company: CompanyModel = Depends(verify_company_api_key)
):
    vehicles = db.query(VehicleModel).filter(VehicleModel.company_id == company.id).all()
    
    result = []
    for v in vehicles:
        v_dict = v.__dict__
        current_status = get_maintenance_status(v.kilometers, v.next_maintenance)
        v_dict["status"] = current_status
        
        # 1. Filtro inteligente por nombre
        if search:
            search_words = normalize_text(search).split()
            norm_name = normalize_text(v.name)
            if not all(word in norm_name for word in search_words):
                continue
                
        # 2. Filtro inteligente por tipo de vehículo
        if v_type:
            type_words = normalize_text(v_type).split()
            norm_vtype = normalize_text(v.v_type)
            if not all(word in norm_vtype for word in type_words):
                continue
                
        # 3. Filtro inteligente por estado de mantenimiento
        if status_filter:
            if normalize_text(current_status) != normalize_text(status_filter):
                continue
                
        result.append(v_dict)
        
    # NUEVO: Si no se encontró nada, devolvemos un 404 con texto claro
    if not result:
        raise HTTPException(
            status_code=404, 
            detail="No se encontraron vehículos que coincidan con los filtros aplicados."
        )
        
    return result

@router.get("/summary")
def get_fleet_summary(
    db: Session = Depends(get_db),
    company: CompanyModel = Depends(verify_company_api_key)
):
    # Traemos todos los vehículos de la empresa autenticada
    vehicles = db.query(VehicleModel).filter(VehicleModel.company_id == company.id).all()
    
    total = len(vehicles)
    al_dia = 0
    proximo = 0
    vencido = 0
    
    # Recorremos y contamos según el estado de mantenimiento actual
    for v in vehicles:
        status = get_maintenance_status(v.kilometers, v.next_maintenance)
        if status == "AL DÍA":
            al_dia += 1
        elif status == "PRÓXIMO":
            proximo += 1
        elif status == "VENCIDO":
            vencido += 1
            
    return {
        "company_name": company.name,
        "total_vehicles": total,
        "status_summary": {
            "al_dia": al_dia,
            "proximo": proximo,
            "vencido": vencido
        }
    }

@router.get("/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    company: CompanyModel = Depends(verify_company_api_key)
):
    db_vehicle = db.query(VehicleModel).filter(
        VehicleModel.id == vehicle_id,
        VehicleModel.company_id == company.id
    ).first()
    
    if not db_vehicle:
        raise HTTPException(status_code=404, detail="Vehículo no encontrado o no pertenece a tu empresa.")
        
    response_data = db_vehicle.__dict__
    response_data["status"] = get_maintenance_status(db_vehicle.kilometers, db_vehicle.next_maintenance)
    return response_data

@router.put("/{vehicle_id}", response_model=VehicleUpdateResponse)
def update_vehicle(
    vehicle_id: int,
    vehicle_update: VehicleUpdate,
    db: Session = Depends(get_db),
    company: CompanyModel = Depends(verify_company_api_key)
):
    db_vehicle = db.query(VehicleModel).filter(
        VehicleModel.id == vehicle_id,
        VehicleModel.company_id == company.id
    ).first()
    
    if not db_vehicle:
        raise HTTPException(status_code=404, detail="Vehículo no encontrado o no pertenece a tu empresa.")
        
    for key, value in vehicle_update.model_dump().items():
        setattr(db_vehicle, key, value)
        
    db.commit()
    db.refresh(db_vehicle)
    
    response_data = db_vehicle.__dict__
    response_data["status"] = get_maintenance_status(db_vehicle.kilometers, db_vehicle.next_maintenance)
    
    return {
        "message": "Vehículo actualizado exitosamente",
        "vehicle": response_data
    }

@router.delete("/{vehicle_id}")
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    company: CompanyModel = Depends(verify_company_api_key)
):
    db_vehicle = db.query(VehicleModel).filter(
        VehicleModel.id == vehicle_id,
        VehicleModel.company_id == company.id
    ).first()
    
    if not db_vehicle:
        raise HTTPException(status_code=404, detail="Vehículo no encontrado o no pertenece a tu empresa.")
        
    db.delete(db_vehicle)
    db.commit()
    
    return {"message": "Vehículo eliminado exitosamente"}