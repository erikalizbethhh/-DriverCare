import cv2
import mediapipe as mp
import numpy as np
from math import dist


class DetectorFatiga:

    def __init__(self):

        self.mp_face_mesh = mp.solutions.face_mesh

        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        self.estado_actual = "Iniciando"

        self.contador_ojos_cerrados = 0

        self.UMBRAL_EAR = 0.22

        self.FRAMES_FATIGA = 15

        self.ojo_izq = [33, 160, 158, 133, 153, 144]

        self.ojo_der = [362, 385, 387, 263, 373, 380]

    def calcular_ear(self, puntos):

        A = dist(puntos[1], puntos[5])

        B = dist(puntos[2], puntos[4])

        C = dist(puntos[0], puntos[3])

        ear = (A + B) / (2.0 * C)

        return ear

    def analizar(self, frame):

        h, w, _ = frame.shape

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        resultado = self.face_mesh.process(rgb)

        if not resultado.multi_face_landmarks:

            self.estado_actual = "No se detecta rostro"

            self.contador_ojos_cerrados = 0

            return frame, self.estado_actual

        rostro = resultado.multi_face_landmarks[0]

        puntos_izq = []

        puntos_der = []

        for indice in self.ojo_izq:

            p = rostro.landmark[indice]

            x = int(p.x * w)

            y = int(p.y * h)

            puntos_izq.append((x, y))

        for indice in self.ojo_der:

            p = rostro.landmark[indice]

            x = int(p.x * w)

            y = int(p.y * h)

            puntos_der.append((x, y))

        ear_izq = self.calcular_ear(puntos_izq)

        ear_der = self.calcular_ear(puntos_der)

        ear = (ear_izq + ear_der) / 2

        for p in puntos_izq:

            cv2.circle(frame, p, 2, (0, 255, 0), -1)

        for p in puntos_der:

            cv2.circle(frame, p, 2, (0, 255, 0), -1)

        cv2.putText(
            frame,
            f"EAR: {ear:.2f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        if ear < self.UMBRAL_EAR:

            self.contador_ojos_cerrados += 1

            if self.contador_ojos_cerrados >= self.FRAMES_FATIGA:

                self.estado_actual = "Fatiga detectada"

            else:

                self.estado_actual = "Ojos cerrados"

        else:

            self.contador_ojos_cerrados = 0

            self.estado_actual = "Estado normal"

        cv2.putText(
            frame,
            self.estado_actual,
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 255),
            2
        )

        return frame, self.estado_actual