

from enum import IntEnum
from os import getenv
import time
from utils.logging_formatter import logger
import project_code as pc
import mlrequests as mlr
from pyplc import create_plc
from utils.detectron2 import Detectron2APIHandler
from utils.yolov8_seg_request import YOLOv8_Segmentation_APIHandler
import sys
from element.element import Element
from bot_telegram import bot
from publisher2 import Publisher2
import pycam
from pycam import Camera


def system_setup(tiempo_espera=5):
    logger.info(f'Esperando {tiempo_espera} segundos a que levanten todos los contenedores...')
    time.sleep(tiempo_espera)
    logger.info('Iniciando sistema...')
    publisher = _load_publisher()
    plc = _load_plc()
    models, cameras = _load_element_models()
    algoritmos = _load_ml()
    return publisher, plc, models, algoritmos, cameras


def _load_ml():
    models_cfg = pc.load_json(getenv("PATH_JSON_ML"))
    models = {}

    for name, model in models_cfg.items():
        if model["ia"] == ml_models.YOLO.name:
            weights = model["weights"]
            models[name] = mlr.YoloAPIHandler(model["url"])
            response = models[name].load_model(model["weights"], slices=model['slices'])
        elif model["ia"] == ml_models.YOLO_SEG.name:
            weights = model["weights"]
            models[name] = YOLOv8_Segmentation_APIHandler(model["url"])
            response = models[name].load_model(model["weights"])
        elif model["ia"] == ml_models.DETECTRON2.name:
            logger.info('Detectron no disponible')
            # weights = model["weights"]
            # models[name] = Detectron2APIHandler(model["url"])
            # response = models[name].load_model(
            #     model["model_cfg"], model["weights"], model["names"])
        else:
            logger.error(f'El modelo ML {name}: no puede ser de tipo: {model["ia"]}.'
                         f'Elige entre: {["YOLO", "YOLO_SEG", "DETECTRON2"]}')
            sys.exit(1)
        if not response['success']:
            logger.error(f'El modelo: {name} no se ha cargado,'
                         f' por el motivo: {response}')
            sys.exit(1)
        logger.info(f'Se ha cargado el modelo: {name} de tipo {model["ia"]}'
                    f' con los weights: {weights}')
    return models


def _load_plc():
    plc = create_plc(getenv("PLC_CONNECTION_TYPE"), getenv("PATH_JSON_PLC"))
    return plc


def conectar_camara():
    '''
    Conecta a las cámaras según el tipo de PYCAM especificado en COMPOSE_PROFILES
    '''
    max_intentos = 5  # Número máximo de intentos
    intento_actual = 0
    source = getenv("COMPOSE_PROFILES", "pycam-lib")  
    logger.info(f"PYCAM_SOURCE: {source}")
    
    if source == "pycam-lib" or any_simulated_connection():
        logger.info("Conectando a las cámaras a través de la librería")
        while intento_actual < max_intentos:
            try:
                # Intenta cargar las cámaras
                cameras = Camera.load_cameras_from_file(getenv('PATH_JSON_CAM'))
                logger.info('Camaras cargadas')

                return cameras  # Retorna las cámaras si la conexión es exitosa
            except Exception as e:
                logger.error(f"Error al conectar con la cámara: {e}")
                intento_actual += 1
                logger.warning(f"Reintentando... Intento {intento_actual} de {max_intentos}")
                time.sleep(3)
        raise Exception("No se pudo conectar con la cámara después de varios intentos.")
    
    elif source == "pycam-api":
        from utils.pycam_requests import PycamRequests
        logger.info("Conectando a las cámaras a través de la API")

        while intento_actual < max_intentos:
            try:
                pycam = PycamRequests()
                pycam.system_setup()
                return pycam
            
            except Exception as e:
                logger.error(f"Error al conectar con la cámara: {e}")
                intento_actual += 1
                logger.warning(f"Reintentando... Intento {intento_actual} de {max_intentos}")
                time.sleep(3)
        raise Exception("No se pudo conectar con la cámara después de varios intentos.")
    
def any_simulated_connection():
    """
    Lee el archivo de configuración de cámaras y verifica que alguna conexión sea 'simulated'
    Returns:
        bool: True si alguna conexión es 'simulated', False en caso contrario
    """
    cfg_cam = pc.load_json(getenv('PATH_JSON_CAM'))
    any_simulated = any(cam_cfg.get('connection') == 'simulated' for cam_cfg in cfg_cam.values())
    return any_simulated

def _load_element_models():
    path_json_model = getenv("PATH_JSON_MODEL")
    models_json = pc.load_json(path_json_model)
    models = {}
    logger.info('Cargando modelos de element: {}'.format(models_json.keys()))
    for model_name in models_json.keys():
        models[model_name] = Element.from_file(path_json_model, model_name)
        logger.info("Modelo cargado: {}".format(model_name))
    cameras = conectar_camara()
    return models, cameras


def _load_publisher():
    backend_host = getenv("BACKEND_HOST", "localhost")
    backend_port = getenv("BACKEND_PORT", getenv("FASTAPI_PORT", "9998"))
    publisher = Publisher2(backend_host, backend_port, 1)
    return publisher


class ml_models(IntEnum):
    YOLO = 1
    YOLO_SEG = 2
    DETETRON2 = 3
