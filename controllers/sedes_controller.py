"""Contain FastAPI route handlers for managing sedes (venues/branches) and their associated.

mesas (tables) in the Reservo application. It provides endpoints for CRUD operations on sedes and
operations related to table management within venues.

The controller handles:
- Creating new sedes
- Retrieving all sedes with pagination support
- Retrieving specific sedes by ID
- Updating existing sedes
- Deleting sedes
- Adding tables (mesas) to sedes
- Retrieving tables by location/area within a sede
- Searching sedes based on various criteria (name, address, VIP table availability)

All endpoints include proper error handling with appropriate HTTP status codes and exception mapping
from custom data layer exceptions (DuplicateException, NotFoundException, ValidationException) to
HTTPException responses.

The module uses SedeDAO for data access operations and follows async/await patterns for non-blocking
I/O operations.

"""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Path, Query, status

from data.exceptions import DuplicateException, NotFoundException, ValidationException
from models.sedes.dao import SedeDAO
from models.sedes.schemas import (
	MesaCreate,
	MesaResponse,
	MesaUpdate,
	SedeCreate,
	SedeResponse,
	SedeUpdate,
)

router = APIRouter(
	prefix='/sedes', tags=['sedes'], responses={404: {'description': 'No encontrado'}}
)

sede_dao = SedeDAO()


@router.post(
	'/',
	response_model=SedeResponse,
	status_code=status.HTTP_201_CREATED,
	summary='Crear una nueva sede',
)
async def create_sede(sede: SedeCreate):
	"""Create a new sede asynchronously.

	Args:
	    sede (SedeCreate): The sede object containing the data to be created.

	Returns:
	    The created sede object from the database.

	Raises:
	    HTTPException: With status code 400 if a DuplicateException occurs (duplicate sede).
	    HTTPException: With status code 500 if any other unexpected error occurs during creation.

	"""
	try:
		sede_dict = sede.model_dump()
		return await sede_dao.create_sede(sede_dict)
	except DuplicateException as e:
		raise HTTPException(status_code=400, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.get('/', response_model=List[SedeResponse], summary='Obtener todas las sedes')
async def get_all_sedes(
	skip: int = Query(0, ge=0, description='Número de registros a saltar'),
	limit: int = Query(100, ge=1, le=1000, description='Límite de registros'),
):
	"""Retrieve all sedes with pagination support.

	Args:
	    skip (int): Number of records to skip. Must be >= 0. Defaults to 0.
	    limit (int): Maximum number of records to return. Must be between 1 and 1000. Defaults to
	            100.

	Returns:
	    List of sede objects.

	Raises:
	    HTTPException: 500 Internal Server Error if an exception occurs during retrieval.

	"""
	try:
		return await sede_dao.get_all_sedes(skip=skip, limit=limit)
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.get('/{sede_id}', response_model=SedeResponse, summary='Obtener una sede por ID')
async def get_sede(sede_id: str = Path(..., description='ID de la sede')):
	"""Retrieve a specific sede (location/branch) by its ID.

	Args:
	    sede_id (str): The unique identifier of the sede to retrieve.

	Returns:
	    Sede: The sede object containing all relevant details.

	Raises:
	    HTTPException: 404 error if the sede is not found.
	    HTTPException: 500 error if an unexpected server error occurs.

	"""
	try:
		return await sede_dao.get_sede(sede_id)
	except NotFoundException as e:
		raise HTTPException(status_code=404, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.put('/{sede_id}', response_model=SedeResponse, summary='Actualizar una sede')
async def update_sede(
	sede_update: SedeUpdate, sede_id: str = Path(..., description='ID de la sede a actualizar')
):
	"""
	Update an existing sede by its ID.

	Args:
	    sede_update (SedeUpdate): The sede update data containing the fields to be updated.
	    sede_id (str): The unique identifier of the sede to be updated.

	Returns:
	    The updated sede object.

	Raises:
	    HTTPException:
	        - status_code 404: If the sede with the given ID is not found.
	        - status_code 500: If an unexpected error occurs during the update process.

	"""
	try:
		update_dict = sede_update.model_dump(exclude_unset=True)
		return await sede_dao.update_sede(sede_id, update_dict)
	except NotFoundException as e:
		raise HTTPException(status_code=404, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.delete('/{sede_id}', status_code=status.HTTP_204_NO_CONTENT, summary='Eliminar una sede')
async def delete_sede(sede_id: str = Path(..., description='ID de la sede a eliminar')):
	"""Delete a sede by its ID.

	Args:
		sede_id (str): The unique identifier of the sede to be deleted.

	Raises:
		HTTPException: 404 error if the sede is not found.
		HTTPException: 500 error if an unexpected server error occurs.

	"""
	try:
		await sede_dao.delete_sede(sede_id)
	except NotFoundException as e:
		raise HTTPException(status_code=404, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.post(
	'/{sede_id}/mesas',
	response_model=SedeResponse,
	status_code=status.HTTP_201_CREATED,
	summary='Agregar una mesa a una sede',
)
async def add_mesa_to_sede(mesa: MesaCreate, sede_id: str = Path(..., description='ID de la sede')):
	"""Add a new mesa (table) to a sede.

	Args:
		mesa (MesaCreate): The mesa object containing the data to be created.
		sede_id (str): The unique identifier of the sede to which the mesa will be added.

	Returns:
		The updated sede object with the new mesa added.

	Raises:
		HTTPException: With status code 404 if the sede is not found.
		HTTPException: With status code 500 if an unexpected error occurs during the operation.

	"""
	try:
		mesa_dict = mesa.model_dump()
		return await sede_dao.add_mesa_to_sede(sede_id, mesa_dict)
	except NotFoundException as e:
		raise HTTPException(status_code=404, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.get(
	'/{sede_id}/mesas/{ubicacion}',
	response_model=List[MesaResponse],
	summary='Obtener mesas por ubicación',
)
async def get_mesas_by_ubicacion(
	sede_id: str = Path(..., description='ID de la sede'),
	ubicacion: str = Path(..., description='Ubicación: terraza, interior, vip, barra, jardin'),
):
	"""Retrieve tables by location within a specific venue.

	This endpoint fetches all tables (mesas) that are located in a specified area
	(ubicación) of a given venue (sede).

	Args:
	    sede_id (str): The unique identifier of the venue/sede where tables are located.
	    ubicacion (str): The location/area type within the venue. Valid values include:
	        - 'terraza': Outdoor terrace area
	        - 'interior': Indoor dining area
	        - 'vip': VIP seating area
	        - 'barra': Bar counter area
	        - 'jardin': Garden area

	Returns:
	    list: A list of tables (mesas) matching the specified location criteria.

	Raises:
	    HTTPException (404): If the venue (sede_id) is not found.
	    HTTPException (500): If an unexpected error occurs during the operation.

	"""
	try:
		return await sede_dao.get_mesas_by_ubicacion(sede_id, ubicacion)
	except NotFoundException as e:
		raise HTTPException(status_code=404, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')


@router.get('/search/', response_model=List[SedeResponse], summary='Buscar sedes por criterios')
async def search_sedes(
	nombre: Optional[str] = Query(None, description='Nombre de la sede (búsqueda parcial)'),
	direccion: Optional[str] = Query(None, description='Dirección (búsqueda parcial)'),
	tiene_mesas_vip: Optional[bool] = Query(None, description='Si tiene mesas VIP'),
):
	"""Search for sedes (venues) based on optional filtering criteria.

	This endpoint allows searching for sedes with partial matching on nombre and direccion,
	and filtering by whether they have VIP tables.

	Args:
	    nombre (Optional[str]): Partial search term for sede name. Case-insensitive regex matching.
	        Defaults to None (no filter).
	    direccion (Optional[str]): Partial search term for sede address. Case-insensitive regex
		                            matching.
	        Defaults to None (no filter).
	    tiene_mesas_vip (Optional[bool]): Filter by VIP table availability.
	        - True: returns only sedes with VIP tables
	        - False: returns only sedes without VIP tables
	        - None: no filter applied (default)

	Returns:
	    List: A list of sede documents matching the search criteria.

	Raises:
	    HTTPException: Status code 500 if an internal error occurs during the search.

	Example:
	    GET /search_sedes?nombre=Centro&tiene_mesas_vip=true
	    Returns sedes with "Centro" in their name that have VIP tables.

	"""
	try:
		query = {}
		if nombre:
			query['nombre'] = {'$regex': nombre, '$options': 'i'}
		if direccion:
			query['direccion'] = {'$regex': direccion, '$options': 'i'}
		if tiene_mesas_vip is not None:
			if tiene_mesas_vip:
				query['mesas.ubicacion'] = 'vip'
			else:
				query['mesas.ubicacion'] = {'$ne': 'vip'}

		return await sede_dao.search_sedes(query)
	except Exception as e:
		raise HTTPException(status_code=500, detail=f'Error interno: {str(e)}')
