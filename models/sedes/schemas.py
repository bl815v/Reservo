from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UbicacionMesa(str, Enum):
	TERRAZA = 'terraza'
	INTERIOR = 'interior'
	VIP = 'vip'
	BARRA = 'barra'
	JARDIN = 'jardin'


class HorarioDia(BaseModel):
	abierto: str = Field(..., pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')
	cerrado: str = Field(..., pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')

	@field_validator('cerrado')
	@classmethod
	def validate_horario(cls, v: str, info: Any) -> str:
		if 'abierto' in info.data and v <= info.data['abierto']:
			raise ValueError('La hora de cierre debe ser posterior a la de apertura')
		return v


class MesaBase(BaseModel):
	numero_mesa: str
	capacidad: int = Field(..., gt=0, le=20)
	ubicacion: UbicacionMesa
	esta_activa: bool = True
	descripcion: Optional[str] = None


class MesaCreate(MesaBase):
	pass


class MesaUpdate(BaseModel):
	capacidad: Optional[int] = Field(None, gt=0, le=20)
	ubicacion: Optional[UbicacionMesa] = None
	esta_activa: Optional[bool] = None
	descripcion: Optional[str] = None


class HorarioSemana(BaseModel):
	lunes: Optional[HorarioDia] = None
	martes: Optional[HorarioDia] = None
	miercoles: Optional[HorarioDia] = None
	jueves: Optional[HorarioDia] = None
	viernes: Optional[HorarioDia] = None
	sabado: Optional[HorarioDia] = None
	domingo: Optional[HorarioDia] = None


class SedeBase(BaseModel):
	nombre: str = Field(..., min_length=3, max_length=100)
	direccion: str
	telefono: str
	correo: EmailStr
	horario_apertura: HorarioSemana


class SedeCreate(SedeBase):
	mesas: List[MesaCreate] = []


class SedeUpdate(BaseModel):
	nombre: Optional[str] = Field(None, min_length=3, max_length=100)
	direccion: Optional[str] = None
	telefono: Optional[str] = None
	correo: Optional[EmailStr] = None
	horario_apertura: Optional[HorarioSemana] = None


class MesaResponse(MesaBase):
	id: str

	model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class SedeResponse(SedeBase):
	id: str
	mesas: List[MesaResponse]
	creado_en: datetime
	actualizado_en: datetime

	model_config = ConfigDict(from_attributes=True, populate_by_name=True)
