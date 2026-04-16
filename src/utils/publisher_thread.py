import threading
import time
import sys
import traceback
from utils.logging_formatter import logger
from os import getenv
# import queue


class HiloIncrementador(threading.Thread):
    first_instance = True
    
    def __init__(self, publisher):
        super().__init__()
        self.new_element = None
        self.publisher = publisher
        self.error = False
        self.is_first_instance = HiloIncrementador.first_instance
        HiloIncrementador.first_instance = False
        self.cerrojo = threading.Lock()
        # self.queue = queue.Queue() # TODO: Implementar cola
        self.plc_connection_type = getenv("PLC_CONNECTION_TYPE")
    
    def post_element(self, new_element):
        self.new_element = new_element
        post = PublisherThread(self.publisher, new_element, self.cerrojo)
        try:
            post.start()
            if self.plc_connection_type == "simulated":
                logger.warning("¡¡¡¡¡¡¡¡¡¡¡¡¡¡¡¡¡SIMULADO!!!!!!!!!!!!!!!")
                logger.info("Esperando 5 segundos para la siguente iteración")
                time.sleep(5) 

        except Exception as e:
            self.publisher.error("Threading error. No se postearán más imágenes")
            logger.error(f"Error al inicializar el hilo: {e}")

class PublisherThread(threading.Thread):
    def __init__(self, publisher, new_element, cerrojo):
        super().__init__()
        self.publisher = publisher
        self.new_element = new_element
        self.cerrojo = cerrojo

    def run(self):
        error = False
        try:
            logger.info("Iniciando publicación del elemento...")
            self.cerrojo.acquire()
            
            if self.new_element is None:
                raise ValueError("No hay elemento para publicar")
                
            tiempo_antes_posteo = time.time()
            
            self.publisher.post_element(self.new_element)
            tiempo_posteo = time.time() - tiempo_antes_posteo
            
            logger.info(f"Estado del elemento: {'OK' if self.new_element.ok else 'KO'}")
            logger.debug("Tiempo posteo: {:.4f} segundos".format(tiempo_posteo))
            
            if tiempo_posteo > 5:
                logger.warning(f"Tiempo de posteo elevado: {tiempo_posteo:.2f} segundos")
            
        except ValueError as ve:
            logger.error(f"Error de validación: {str(ve)}")
            self.error = True
        except ConnectionError as ce:
            logger.error(f"Error de conexión al publicar: {str(ce)}")
            self.error = True
        except Exception as e:
            ex_type, ex_value, ex_traceback = sys.exc_info()
            logger.error("Error inesperado en el hilo:")
            logger.error(''.join(traceback.format_exception(ex_type, ex_value, ex_traceback)))
            logger.error(f"Detalles adicionales: {str(e)}")
            self.error = True
            
        finally:
            self.cerrojo.release()
        
        