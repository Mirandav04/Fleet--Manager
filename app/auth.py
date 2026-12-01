from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import CompanyModel

def verify_company_api_key(
    x_company_id: int = Header(...),
    x_api_key: str = Header(...),
    db: Session = Depends(get_db)
):
    """
    Verifica que la empresa exista y que la API Key coincida exactamente.
    Si falla en algo, rechaza la petición de inmediato con un 401 o 403.
    """
    company = db.query(CompanyModel).filter(CompanyModel.id == x_company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada.")
    
    if company.api_key != x_api_key:
        raise HTTPException(status_code=403, detail="API Key inválida para esta empresa.")
        
    return company