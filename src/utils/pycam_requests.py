from os import getenv
import requests
import cv2
import numpy as np

class PycamRequests:
    def __init__(self):
        self.port = getenv('PYCAM_PORT')
        self.url = f"http://localhost:{self.port}"
        self.scan_cameras_on_start = getenv('SCAN_CAMERAS_ON_START', 'true').lower()


    def system_setup(self):
        if self.scan_cameras_on_start in ['true', 'overwrite']:
            self._add_all_connected_cameras()
        
        self._start_all_cameras()
    
    def get_image(self, camera_name):
        '''
        args:
            camera_name: str
        returns:
            image: numpy.ndarray

        EXAMPLE:
        for view_name in new_element.views:
            new_element.views[str(view_name)].img = cameras.get_image("camera_1")

        '''
        response = requests.get(f"{self.url}/image/{camera_name}/trigger_on", headers={"accept": "image/jpeg"})

        if response.status_code == 200:
            image = cv2.imdecode(np.frombuffer(response.content, np.uint8), cv2.IMREAD_COLOR)
            return image
        else:
            raise Exception(f"Error al obtener la imagen: {response.status_code} - {response.text}")

    def _request_get(self, endpoint):
        response = requests.get(f"{self.url}/{endpoint}")
        return response.json()
        
    def _add_all_connected_cameras(self):
        response = requests.post(
            f"{self.url}/cameras/add_all_connected_cameras_as_genicam/harvesters",
            params={"overwrite": True if self.scan_cameras_on_start == 'overwrite' else False},
            headers={"accept": "application/json"}
        )
        return response.json()
    
    def _start_all_cameras(self):
        response = requests.post(
            f"{self.url}/connection/start_all_cameras",
            headers={"accept": "application/json"}
        )
        return response.json()
