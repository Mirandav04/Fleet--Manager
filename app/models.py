from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class CompanyModel(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    api_key = Column(String, unique=True, index=True, nullable=False)

    # Relación con los vehículos de la empresa
    vehicles = relationship("VehicleModel", back_populates="company")

class VehicleModel(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    name = Column(String, index=True, nullable=False)
    v_type = Column(String, nullable=False)
    kilometers = Column(Integer, nullable=False)
    next_maintenance = Column(Integer, nullable=False)

    # Relación inversa con la empresa
    company = relationship("CompanyModel", back_populates="vehicles")