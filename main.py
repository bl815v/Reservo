import os
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# from data.database import Base, engine

# Base.metadata.create_all(bind=engine)

app = FastAPI(
	title='Reservo',
	description='Web app for managing restaurant reservations.',
	version='0.1.0',
)

app.add_middleware(
	CORSMiddleware,
	allow_origins=['*'],
	allow_credentials=True,
	allow_methods=['*'],
	allow_headers=['*'],
)

if getattr(sys, 'frozen', False):
	BASE_PATH = getattr(sys, '_MEIPASS', os.path.abspath('.'))
else:
	BASE_PATH = os.path.abspath('.')

static_path = os.path.join(BASE_PATH, 'static')
app.mount('/static', StaticFiles(directory=static_path), name='static')
