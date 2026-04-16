from os import getenv
import time
import copy
import project_code as pc
from system_setup import system_setup
from utils.logging_formatter import logger
import element.utils as utils
import threading
import traceback
import sys
from utils.publisher_thread import HiloIncrementador


def main():
    publisher, plc, models, algoritmos, cameras = system_setup()
    publisher.post_references(models, getenv("PATH_JSON_MODEL"))
    logger.info("Todo cargado correctamente, iniciando bucle principal...")
    publisher.log("Arrancando con un log")
    publisher.warning("Arrancando con un warning")
    publisher.error("Arrancando con un error")
    hilo_publisher = HiloIncrementador(publisher) 
    pycam_api = getenv('COMPOSE_PROFILES', 'pycam-lib') == 'pycam-api' #You can use this variable to check if the pycam-api is used

    while True:
        plc.heartbeat()
        pc.check_cameras_status(cameras, publisher)
        publisher.login()
        logger.info(f"Modelos: {models}")
        model = models["pieza_encrimesa"]
        publisher.put_current_reference(model.model)
        model = publisher.update_new_element(models)
        new_element = copy.deepcopy(model)

        # Example button as trigger to start process (must be enabled in the client and defined in the .env)
        '''
        button_name = getenv('BUTTON_NAME', 'trigger')
        pc.wait_for_button(button_name, publisher)
        '''
        # Example to use pycam-api
        '''
        if pycam_api and plc.new_element():
            for view_name in new_element.views:
                new_element.views[str(view_name)].img = cameras.get_image("camera_1") # system_setup() returns PycamRequests object as "cameras"
        '''
        
        while new_element.views_sequence: #en caso de que tengamos una lista de vistas, si no se puede eliminar
            if plc.new_element():
            # if True: #para simular triggers seguidos
                logger.info("------Nuevo elemento------")
                new_element.update_views(cameras)

                detections = utils.get_detections(
                    algoritmos["yolo_encrimesa"], new_element)
                logger.info('Detecciones: {}'.format(
                    detections))
                new_element.update_rois(detections)
                new_element.apply_thresholds()
            else: 
                logger.debug("NO se ha detectado elemento nuevo")
                time.sleep(.05)
                continue
        # new_element = utils.classify_rois(
        #     algoritmos["yolo_defectos"], new_element)
        new_element.apply_thresholds()
        # logger.info("\n Elemento actualizado: {}".
        #             format(new_element.get_info()))
        
        logger.info("El elemento esta: {}".format(new_element.ok))

        hilo_publisher.post_element(new_element)


if __name__ == '__main__':
    sys.excepthook = pc.excepthook
    main()
