from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from bson import ObjectId
from data.exceptions import DuplicateException, NotFoundException
from models.sedes.dto import MesaDTO, SedeDTO
from pymongo.collection import Collection

from data.database import Database


class SedeDAO:
	def __init__(self):
		self.db = Database.get_database()
		self.collection: Collection = self.db['sedes']

	async def create_sede(self, sede_data: Dict[str, Any]) -> Dict[str, Any]:
		existing = self.collection.find_one({'nombre': sede_data['nombre']})
		if existing:
			raise DuplicateException(f'Ya existe una sede con el nombre: {sede_data["nombre"]}')

		data_to_insert = SedeDTO.from_create(sede_data)

		result = self.collection.insert_one(data_to_insert)

		created = self.collection.find_one({'_id': result.inserted_id})
		return SedeDTO.to_dict(created)

	async def get_sede(self, sede_id: str) -> Optional[Dict[str, Any]]:
		try:
			sede = self.collection.find_one({'_id': ObjectId(sede_id)})
			if not sede:
				raise NotFoundException(f'Sede con ID {sede_id} no encontrada')
			return SedeDTO.to_dict(sede)
		except Exception as e:
			raise NotFoundException(f'Error al buscar sede: {str(e)}')

	async def get_all_sedes(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
		cursor = self.collection.find().skip(skip).limit(limit)
		sedes = list(cursor)
		return [SedeDTO.to_dict(sede) for sede in sedes]

	async def update_sede(self, sede_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
		data_to_update = SedeDTO.from_update(update_data)

		result = self.collection.update_one({'_id': ObjectId(sede_id)}, {'$set': data_to_update})

		if result.matched_count == 0:
			raise NotFoundException(f'Sede con ID {sede_id} no encontrada')

		updated = self.collection.find_one({'_id': ObjectId(sede_id)})
		return SedeDTO.to_dict(updated)

	async def delete_sede(self, sede_id: str) -> bool:
		result = self.collection.delete_one({'_id': ObjectId(sede_id)})
		if result.deleted_count == 0:
			raise NotFoundException(f'Sede con ID {sede_id} no encontrada')
		return True

	async def search_sedes(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
		cursor = self.collection.find(query)
		sedes = list(cursor)
		return [SedeDTO.to_dict(sede) for sede in sedes]

	async def add_mesa_to_sede(self, sede_id: str, mesa_data: Dict[str, Any]) -> Dict[str, Any]:
		mesa_dict = MesaDTO.from_create(mesa_data)

		mesa_dict['_id'] = ObjectId()

		result = self.collection.update_one(
			{'_id': ObjectId(sede_id)}, {'$push': {'mesas': mesa_dict}}
		)

		if result.matched_count == 0:
			raise NotFoundException(f'Sede con ID {sede_id} no encontrada')

		updated = self.collection.find_one({'_id': ObjectId(sede_id)})
		return SedeDTO.to_dict(updated)

	async def update_mesa_in_sede(
		self, sede_id: str, mesa_id: str, update_data: Dict[str, Any]
	) -> Dict[str, Any]:
		set_updates = {}
		for key, value in update_data.items():
			set_updates[f'mesas.$.{key}'] = value

		set_updates['mesas.$.actualizado_en'] = datetime.now(timezone.utc)

		result = self.collection.update_one(
			{'_id': ObjectId(sede_id), 'mesas._id': ObjectId(mesa_id)}, {'$set': set_updates}
		)

		if result.matched_count == 0:
			raise NotFoundException('Sede o mesa no encontrada')

		updated = self.collection.find_one({'_id': ObjectId(sede_id)})
		return SedeDTO.to_dict(updated)

	async def get_mesas_by_ubicacion(self, sede_id: str, ubicacion: str) -> List[Dict[str, Any]]:
		sede = await self.get_sede(sede_id)
		return [mesa for mesa in sede.get('mesas', []) if mesa.get('ubicacion') == ubicacion]
