import os
import sys
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from controllers.sedes_controller import router as sedes_router
from data.database import Database


@asynccontextmanager
async def lifespan(app: FastAPI):
	print('Iniciando aplicación Reservo...')
	Database.get_connection()
	yield
	print('Cerrando aplicación...')
	Database.close_connection()


app = FastAPI(
	title='Reservo',
	description='Web app for managing restaurant reservations.',
	version='0.1.0',
	lifespan=lifespan,
)

app.add_middleware(
	CORSMiddleware,
	allow_origins=['*'],
	allow_credentials=True,
	allow_methods=['*'],
	allow_headers=['*'],
)

app.include_router(sedes_router)

if getattr(sys, 'frozen', False):
	BASE_PATH = getattr(sys, '_MEIPASS', os.path.abspath('.'))
else:
	BASE_PATH = os.path.abspath('.')

static_path = os.path.join(BASE_PATH, 'static')
app.mount('/static', StaticFiles(directory=static_path), name='static')


@app.get('/')
async def root():
	return {
		'message': 'Bienvenido a Reservo API',
		'version': '0.1.0',
		'docs': '/docs',
		'endpoints': {'sedes': '/sedes', 'mesas': '/sedes/{id}/mesas'},
	}


@app.get('/health')
async def health_check():
	return {
		'status': 'healthy',
		'database': 'connected',
		'timestamp': datetime.now(datetime.timezone.utc).isoformat(),
	}
