import cv2
import mediapipe as mp
import pygame
import random
import numpy as np
import sys
import os

# --- SOPORTE PARA ARCHIVOS DENTRO DEL EXE ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- CONFIGURACIÓN DE AUDIO ---
pygame.mixer.init()
pygame.mixer.set_num_channels(16)

sound_files = ["kick.wav", "snare.wav", "hihat_closed.wav", "hihat_open.wav", 
               "synth_low.wav", "synth_high.wav", "vocal_1.mp3", "vocal_2.wav", 
               "cat.wav", "cat2.wav", "hit.mp3", "guitar.mp3"]

sounds = []
for f in sound_files:
    try:
        sounds.append(pygame.mixer.Sound(resource_path(f"sounds/{f}")))
    except:
        sounds.append(None)

# --- CONFIGURACIÓN IA ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.8, max_num_hands=2)

# --- VARIABLES DE ESTADO ---
loop_mode_active = False
pads = [] 
pad_colors = [(255, 50, 50), (50, 255, 50), (50, 50, 255), (255, 255, 50),
              (255, 50, 255), (50, 255, 255), (255, 128, 0), (128, 0, 255),
              (0, 255, 128), (128, 255, 0), (255, 200, 200), (200, 255, 200)]

def draw_waveform(img, x, y, w, h, active, color):
    line_color = color if active else (70, 70, 70)
    points = 10
    for i in range(points):
        bar_h = random.randint(15, h-25) if active else 8
        cv_x = x + (i * (w // points)) + (w // (points * 2))
        cv2.line(img, (cv_x, y + h//2 - bar_h//2), (cv_x, y + h//2 + bar_h//2), line_color, 2)

def is_hand_open(hand_landmarks):
    tips = [8, 12, 16, 20]
    bases = [6, 10, 14, 18]
    count = 0
    for t, b in zip(tips, bases):
        if hand_landmarks.landmark[t].y < hand_landmarks.landmark[b].y:
            count += 1
    return count >= 3

# --- INICIALIZACIÓN ---
cap = cv2.VideoCapture(0)
window_name = "Sampler"
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

while cap.isOpened():
    success, frame = cap.read()
    if not success: break
    frame = cv2.flip(frame, 1)
    
    # --- FIX PARA EL ERROR NULL WINDOW ---
    # Obtenemos dimensiones del frame primero para evitar el error
    f_h, f_w, _ = frame.shape
    try:
        # Solo intenta medir la ventana si ya existe
        rect = cv2.getWindowImageRect(window_name)
        if rect and len(rect) == 4:
            _, _, win_w, win_h = rect
        else:
            win_w, win_h = f_w, f_h
    except:
        win_w, win_h = f_w, f_h

    if win_w <= 0 or win_h <= 0: win_w, win_h = f_w, f_h
    
    frame = cv2.resize(frame, (win_w, win_h))
    scr_h, scr_w, _ = frame.shape

    # Lógica de Pads
    cols, rows = 4, 3
    total_grid_w, total_grid_h = int(scr_w * 0.85), int(scr_h * 0.70)
    pad_w, pad_h = total_grid_w // cols, total_grid_h // rows
    gap = int(min(win_w, win_h) * 0.02)
    offset_x, offset_y = (scr_w - total_grid_w) // 2, (scr_h - total_grid_h) // 2 + 30

    if not pads:
        for i in range(12):
            pads.append({"active": False, "looping": False, "sound_idx": i, "cooldown": 0, "base_color": pad_colors[i]})
    
    for idx, pad in enumerate(pads):
        r, c = idx // cols, idx % cols
        pad["rect"] = (offset_x + c * pad_w + gap, offset_y + r * pad_h + gap, pad_w - gap*2, pad_h - gap*2)

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    finger_tips = []
    hands_open_count = 0

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            ix, iy = int(hand_lms.landmark[8].x * scr_w), int(hand_lms.landmark[8].y * scr_h)
            cv2.circle(frame, (ix, iy), 9, (0, 255, 0), -1) 
            finger_tips.append((ix, iy))
            if is_hand_open(hand_lms): hands_open_count += 1

    if hands_open_count == 2: loop_mode_active = True

    for pad in pads:
        px, py, pw, ph = pad["rect"]
        is_touching = any(px < fx < px + pw and py < fy < py + ph for fx, fy in finger_tips)
        if is_touching and pad["cooldown"] == 0:
            sound = sounds[pad["sound_idx"]]
            if sound:
                if loop_mode_active:
                    if not pad["looping"]:
                        pygame.mixer.Channel(pad["sound_idx"]).play(sound, loops=-1)
                        pad["looping"] = True
                    else:
                        pygame.mixer.Channel(pad["sound_idx"]).stop()
                        pad["looping"] = False
                    pad["cooldown"] = 15
                else:
                    sound.play()
                    pad["active"] = True
        
        if not is_touching: pad["active"] = False
        if pad["cooldown"] > 0: pad["cooldown"] -= 1

        is_on = (pad["active"] or pad["looping"])
        current_color = pad["base_color"] if is_on else (50, 50, 50)
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), current_color, 2 if is_on else 1)
        draw_waveform(frame, px, py, pw, ph, is_on, pad["base_color"])

# ... al final del bucle while ...
    cv2.imshow(window_name, frame)
    
    # Presiona 'q' para salir o la tecla ESC (27)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q') or key == 27: 
        break

# Esta parte es VITAL para que la cámara se apague al cerrar
cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()
sys.exit()