from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from bson import ObjectId

from data.exceptions import ValidationException


class MesaDTO:
	@staticmethod
	def to_dict(mesa_dict: Dict[str, Any]) -> Dict[str, Any]:
		result = mesa_dict.copy()

		if '_id' in result:
			result['id'] = str(result['_id'])
			del result['_id']
		elif 'id' not in result:
			result['id'] = str(ObjectId())

		if 'esta_activa' not in result:
			result['esta_activa'] = True

		return result

	@staticmethod
	def from_create(mesa_data: Dict[str, Any]) -> Dict[str, Any]:
		if 'numero_mesa' not in mesa_data or not mesa_data['numero_mesa']:
			raise ValidationException('El número de mesa es requerido')

		if 'capacidad' not in mesa_data or mesa_data['capacidad'] <= 0:
			raise ValidationException('La capacidad debe ser mayor a 0')

		if 'ubicacion' not in mesa_data:
			raise ValidationException('La ubicación es requerida')

		document = {
			'_id': ObjectId(),
			'numero_mesa': mesa_data['numero_mesa'],
			'capacidad': mesa_data['capacidad'],
			'ubicacion': mesa_data['ubicacion'],
			'esta_activa': mesa_data.get('esta_activa', True),
		}

		if 'descripcion' in mesa_data and mesa_data['descripcion']:
			document['descripcion'] = mesa_data['descripcion']

		return document

	@staticmethod
	def from_update(update_data: Dict[str, Any]) -> Dict[str, Any]:
		"""Prepara datos de actualización para MongoDB"""
		result = update_data.copy()

		result['actualizado_en'] = datetime.now(timezone.utc)

		return result


class SedeDTO:
	@staticmethod
	def to_dict(sede_dict: Dict[str, Any]) -> Dict[str, Any]:
		result = sede_dict.copy()

		if '_id' in result:
			result['id'] = str(result['_id'])
			del result['_id']

		if 'mesas' in result and result['mesas']:
			result['mesas'] = [MesaDTO.to_dict(mesa) for mesa in result['mesas']]

		for field in ['creado_en', 'actualizado_en']:
			if field in result and not isinstance(result[field], datetime):
				# Si es string, convertir a datetime
				if isinstance(result[field], str):
					try:
						result[field] = datetime.fromisoformat(result[field].replace('Z', '+00:00'))
					except:
						result[field] = datetime.now(timezone.utc)

		return result

	@staticmethod
	def from_create(sede_data: Dict[str, Any]) -> Dict[str, Any]:
		required_fields = ['nombre', 'direccion', 'telefono', 'correo', 'horario_apertura']
		for field in required_fields:
			if field not in sede_data or not sede_data[field]:
				raise ValidationException(f'El campo {field} es requerido')

		if '@' not in sede_data['correo']:
			raise ValidationException('El correo electrónico no es válido')

		now = datetime.now(timezone.utc)
		result = sede_data.copy()

		result['creado_en'] = now
		result['actualizado_en'] = now

		if 'mesas' in result and result['mesas']:
			result['mesas'] = [MesaDTO.from_create(mesa) for mesa in result['mesas']]

		return result

	@staticmethod
	def from_update(update_data: Dict[str, Any]) -> Dict[str, Any]:
		result = update_data.copy()

		result['actualizado_en'] = datetime.now(timezone.utc)

		return result

	@staticmethod
	def validate_sede_data(sede_data: Dict[str, Any]) -> None:
		required_fields = ['nombre', 'direccion', 'telefono', 'correo']
		for field in required_fields:
			if field not in sede_data or not sede_data[field]:
				raise ValidationException(f'El campo {field} es requerido')

		if '@' not in sede_data['correo']:
			raise ValidationException('El correo electrónico no es válido')

		if 'horario_apertura' in sede_data:
			if not isinstance(sede_data['horario_apertura'], dict):
				raise ValidationException('El horario_apertura debe ser un objeto')
