import cv2
import requests
import numpy as np

from detector import DetectorFatiga


class SistemaIA:

    def __init__(self, url_esp32):

        self.url_esp32 = url_esp32

        self.detector = DetectorFatiga()

        self.estado = "Iniciando"

        self.activo = True

    def obtener_frame(self):

        try:

            respuesta = requests.get(
                self.url_esp32,
                stream=True,
                timeout=5
            )

            bytes_imagen = bytes()

            for chunk in respuesta.iter_content(chunk_size=1024):

                bytes_imagen += chunk

                a = bytes_imagen.find(b'\xff\xd8')

                b = bytes_imagen.find(b'\xff\xd9')

                if a != -1 and b != -1:

                    jpg = bytes_imagen[a:b+2]

                    bytes_imagen = bytes_imagen[b+2:]

                    imagen = cv2.imdecode(
                        np.frombuffer(jpg, dtype=np.uint8),
                        cv2.IMREAD_COLOR
                    )

                    return imagen

        except:

            return None

        return None

    def ejecutar(self):

        while self.activo:

            frame = self.obtener_frame()

            if frame is None:

                self.estado = "No se detecta rostro"

                continue

            frame, estado = self.detector.analizar(frame)

            self.estado = estado

            cv2.imshow("DriverCare", frame)

            tecla = cv2.waitKey(1)

            if tecla == 27:

                self.activo = False

                break

        cv2.destroyAllWindows()

    def obtener_estado(self):

        return self.estado