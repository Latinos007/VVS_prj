import cv2
import numpy as np
import torch
from multiprocessing import shared_memory
from ultralytics import YOLO
import camera_rotation as cr
import time

# ардуино
arduino = cr.CameraHolder('COM3', 9600)
arduino.setAngle(90, 90)

model = YOLO("yolov8n.pt")  # модель
model = model.to('cuda')

cap = cv2.VideoCapture(1)  # вебка

speed = 0.01
target_obj = 0
# текущие углы
gor = 90
vert = 90

# буффер baundbox`а
DEF_BUF = 10
buffer = DEF_BUF
buffer_box = None

# общая озу
H, W = 480, 640
shmv = shared_memory.SharedMemory(name="video_buffer", create=True, size=H * W * 3)
frame_to_memory = np.ndarray((H, W, 3), dtype=np.uint8, buffer=shmv.buf)

while True:
    time.sleep(0.1)

    try:
        shmt = shared_memory.SharedMemory('target', size=1)
    except:
        pass
    else:
        target_obj = shmt.buf[0]

    recorded, frame = cap.read()

    if not recorded:
        break

    results = model(frame, verbose=False)[0]
    person_box = None

    # проверка на наличие человека
    for box in results.boxes:
        if int(box.cls[0]) == target_obj:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            person_box = (x1, y1, x2, y2)
            break

    if person_box or (buffer_box and buffer > 0):
        if person_box:
            buffer = DEF_BUF
            buffer_box = person_box
        else:
            buffer -= 1
            person_box = buffer_box

        x1, y1, x2, y2 = person_box

        # центр коробки и центр кадра
        target_x = (x1 + x2) // 2
        target_y = (y1 + y2) // 2
        frame_x = frame.shape[1] // 2
        frame_y = frame.shape[0] // 2

        # сдвиг камеры
        if abs(target_x - frame_x) > 8:
            gor -= (target_x - frame_x) * speed
        if abs(target_y - frame_y) > 4:
            vert -= (target_y - frame_y) * speed
        gor = max(0, min(180, gor))
        vert = max(45, min(180, vert))

        arduino.setAngle(int(gor), int(vert))  # установка нужного угла

        # отрисовка центров и boundbox
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
        cv2.circle(frame, (target_x, target_y), 5, (0, 0, 255), -1)
        cv2.circle(frame, (frame_x, frame_y), 5, (255, 0, 0), -1)

    # cv2.imshow("target capture", frame)  # вывод изображения на экран

    # запись кадра в ОЗУ
    frame = cv2.resize(frame, (W, H))
    np.copyto(frame_to_memory, frame)

    if cv2.waitKey(1) == 27:  # esc
        break

shmv.close()
shmv.unlink()
cap.release()
cv2.destroyAllWindows()
