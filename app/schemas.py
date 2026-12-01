from pydantic import BaseModel

class VehicleCreate(BaseModel):
    name: str
    v_type: str
    kilometers: int
    next_maintenance: int

class VehicleUpdate(BaseModel):
    name: str
    v_type: str
    kilometers: int
    next_maintenance: int

class VehicleResponse(VehicleCreate):
    id: int
    company_id: int
    status: str

    class Config:
        from_attributes = True

class VehicleUpdateResponse(BaseModel):
    message: str
    vehicle: VehicleResponse    