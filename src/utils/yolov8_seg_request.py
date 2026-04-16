import numpy as np
import requests
import cv2


class YOLOv8_Segmentation_APIHandler:
    """Detectron2 API Handler.
    Args:
        url (str): url to api. e.g. "http://detectron2:8080"
        path_cfg (str): Path to the config file.
        path_weights (str): Path to the weights file.
        path_names (str): Path to the names file (a txt file with the names of classes)
    """
    def __init__(self, base_url):
        self.base_url = base_url
        self.load_model_path = self.base_url + "models/load_model"
        self.predict_image_detections = self.base_url + "models/segment_image_detections"
        self.slices = False

    def load_model(self, path_weights):
        """Load a model from a config file and weights file.
        Args:
            path_cfg (str): Path to the config file.
            path_weights (str): Path to the weights file.
            path_names (str): Path to the names file (a txt file with the names of classes)
        Returns:
            model: Model loaded from the config file and weights file.
        """
        params = {
            "model_name": path_weights
        }
        response = requests.post(self.load_model_path, params=params)
        self._http_check(response)
        self._api_ml_check(response.json())
        return response.json()

    def predict_img_detections(self, img, thresh=None, inference_size=None, url=None):
        """Inference in detectron2. send image, return detections.

        Args:
            url (str): url to api. e.g. "http://detectron2:8080"
            img (np.ndarray): opencv image to infer.

        Returns:
            list: List of detections.
            e.g.  [{"object": "etiqueta_ko","confidence": 0.99,"detections": {"bbox": [0.15, 0.44, 0.04, 0.51], "contours": [{"x": 0.13, "y": 0.19}, {"x": 0.13, "y": 0.19}, {"x": 0.13, "y": 0.19}]}},
                {"object": "barra","confidence": 0.99,"detections": {"bbox": [0.15, 0.44, 0.04, 0.51], "contours": [{"x": 0.13, "y": 0.19}, {"x": 0.13, "y": 0.19}, {"x": 0.13, "y": 0.19}]}}]
        """
        img_dict = self._img_from_opencv_to_dict(img)
        # params = {'thresh': thresh, 'inference_size': inference_size,
        #             "url": stream_url}

        response = requests.post(self.predict_image_detections, files=img_dict, params=None)
        self._http_check(response)
        self._api_ml_check(response.json())
        return response.json()

    def _http_check(self, response):
        """Check if the response is ok.
        Args:
            response (requests.Response): Response from the request.
        """
        if response.status_code != 200:
            raise Exception("Error HTTP code: {} \n Response: {}".format(response.status_code, response.text))

    def _img_from_buffer_to_opencv(self, img_buffer):
        """Help function to convert a bytes like image to opencv image.
        Args:
            img_buffer (bytes): Image in buffer, bytes like object.
        Returns:
            np.ndarray: Image ready for opencv.
        """
        img_numpy = np.frombuffer(img_buffer, np.uint8)
        return cv2.imdecode(img_numpy, 1)

    def _img_from_opencv_to_dict(self, img, dict_key="image"):
        """Prepare an image to send it to our ML APIs as a dict.
        Args:
            img (np.ndarray): Opencv image.
            dict_key (str, optional): Dictionary key for the image. Defaults to \
    "image".
        Returns:
            dict: dictionary like this: {dict_key: img_bytes}
        """
        imencoded = cv2.imencode(".jpg", img)[1]
        return {dict_key: imencoded.tobytes()}

    def _api_ml_check(self, response):
        """Check if the response is ok.
        Args:
            response (requests.Response): Response from the request.
        """
        if not response['success']:
            raise Exception("Error in model {}, response: {}: ".format(self.base_url, response['data']))

if __name__ == '__main__':
    detectron2 = YOLOv8_Segmentation_APIHandler("http://localhost:3000/")
    print("uno")
    detectron2.load_model("etiqueta_yolov8s-seg.pt")
    print("dos")

    img = cv2.imread("/home/manu/github/yolov8-api/volumes/dataset/train/images/2_10_Freno_picado2_1.jpg")
    detections = detectron2.predict_img_detections(img)