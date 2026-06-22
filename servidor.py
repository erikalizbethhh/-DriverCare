from flask import Flask
from flask import jsonify

from sistema_iia import SistemaIA

import threading


app = Flask(__name__)


# URL MJPEG del ESP32-CAM
# Ejemplo:
# http://192.168.1.150:81/stream

# Solicita la IP del ESP32-CAM al iniciar

ip = input("Ingrese la IP del ESP32-CAM: ").strip()

# Construye automáticamente la URL del stream

URL_ESP32 = f"http://{ip}:81/stream"

print(f"Conectando a {URL_ESP32}")

sistema = SistemaIA(URL_ESP32)

@app.route('/')

def inicio():

    return "DriverCare funcionando"


@app.route('/estado')

def estado():

    return jsonify({

        "estado": sistema.obtener_estado()

    })


def iniciar_ia():

    sistema.ejecutar()


if __name__ == '__main__':

    hilo = threading.Thread(
        target=iniciar_ia,
        daemon=True
    )

    hilo.start()

    app.run(

        host='0.0.0.0',

        port=5000,

        debug=False,

        threaded=True

    )