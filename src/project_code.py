import json
from utils.logging_formatter import logger
import sys
import requests
from os import getenv
from utils.pycam_requests import PycamRequests
import time
import traceback as tb


def load_json(path):
    """Load json file.
    Args:
        path (str): string with the path to the json files.
                    e.g. "/data/model.json"
    Returns:
        dict: json parsed as python dictionary.
    """
    with open(path) as json_file:
        return json.load(json_file)
    
def excepthook(exctype, value, traceback_obj):
    logger.error("Excepción no capturada en el hilo:")
    logger.error(''.join(tb.format_exception(exctype, value, traceback_obj)))


def check_cameras_status(cameras, publisher):
    """This check if the cameras are correctly connected while executing the program.

    Args:
        cameras (dict): cameras dictionary
    """
    cams = load_json(getenv('PATH_JSON_CAM'))
    if isinstance(cameras, PycamRequests):
        #TODO: healthcheck via pycam_api
        return
    else:
        for camera in cameras:
            if cams[camera]['connection'] != 'simulated' and cams[camera]['ip'] is not None:
                status = cameras[camera].check_connection(timeout=2)
                if status is None:
                    publisher.error(f'Se ha perdido la comunicacion con la camara: {camera}')
                    sys.exit(1)

def get_public_button(button_name):
    request = requests.get(f'http://localhost:8000/api/buttons/{button_name}')
    if request.json()['value']:
        button_pressed = True
        requests.put(f'http://localhost:8000/api/buttons/public/value/{button_name}?value=false')
    else:
        button_pressed = False
    return button_pressed

def get_private_button(button_name):
    request = requests.get(f'http://localhost:8000/api/buttons/{button_name}')
    if request.json()['value']:
        button_pressed = True
        requests.put(f'http://localhost:8000/api/buttons/private/value/{button_name}?value=false')
    else:
        button_pressed = False
    return button_pressed

def wait_for_button(button_name, publisher):
    last_log_time = time.time()
    try:
        while not get_public_button(button_name):
            current_time = time.time()
            if current_time - last_log_time >= 2.5:
                logger.warning(f"Esperando a que se pulse el botón '{button_name}'")
                last_log_time = current_time
                publisher.login()
            time.sleep(0.05)
            continue
    except Exception as e:
        logger.error(f"Error. No se pudo obtener el botón '{button_name}': {e}")
        time.sleep(5)
        sys.exit(1)
