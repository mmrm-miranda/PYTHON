import cv2
import math
import mediapipe as mp

#Cargamos la herramienta de malla facial de forma directa
import mediapipe.python.solutions.face_mesh as mp_face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Cargamos tus imágenes (veo en tu carpeta que son .jpeg)
imgs = {
     "base": cv2.imread('dientes.jpeg'),
     "grito": cv2.imread('gritando.jpeg'),
     "triste": cv2.imread('triste.jpeg'),
     "lengua": cv2.imread('lengua.jpeg'),
    "sospecha": cv2.imread('sospecha.jpeg') }

cap = cv2.VideoCapture(0)

print("Si ves este mensaje, el código ya superó los errores. ¡Abre la boca!")

while cap.isOpened():
    success, frame = cap.read()
    if not success: break
    # Procesar cara
    results = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    img_final = imgs["base"]

    if results.multi_face_landmarks:
         res = results.multi_face_landmarks[0].landmark
        # Medir distancia entre labio superior (13) e inferior (14)
         dist_boca = math.sqrt((res[13].x - res[14].x)**2 + (res[13].y - res[14].y)**2)
        
         if dist_boca > 0.08: img_final = imgs["grito"]
         elif dist_boca > 0.04: img_final = imgs["lengua"]

     # Redimensionar y mostrar
    if img_final is not None:
         img_res = cv2.resize(img_final, (600, 600))
         cv2.imshow('Gato Project', img_res)

    if cv2.waitKey(5) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()