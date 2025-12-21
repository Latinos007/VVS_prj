import cv2
import numpy as np
from multiprocessing import shared_memory
from collections import deque
from pathlib import Path
from datetime import datetime
import time

FPS = 25
H, W = 480, 640

DIR = Path("recordings")
DIR.mkdir(exist_ok=True)

video_buffer = deque(maxlen=FPS * 60 * 10)

shmv = shared_memory.SharedMemory("video_buffer")
frame_stream = np.ndarray((H, W, 3), dtype=np.uint8, buffer=shmv.buf)


def save_video(buf, target_dir, fps, H, W):
    if len(buf) < 300:
        print("Не сохранено: запись слишком короткая.")

    rec_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = target_dir / f"recording_{rec_time}.mp4"

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(filename, fourcc, fps, (W, H))
    for f in buf:  # запись кадров
        out.write(f)
    out.release()

    print(f"Сохранено: {filename}, дительность {len(buf) / 60} секунд)")


first_seen = None
last_seen = None
capture_gap = 0
person_captured = shared_memory.SharedMemory("capture_status")

while True:
    if person_captured.buf[0] == 1:
        if first_seen == None:
            first_seen = datetime.now()
        else:
            last_seen = datetime.now()

    if first_seen and last_seen:
        capture_gap = (last_seen - first_seen).total_seconds()
    elif first_seen and (datetime.now() - first_seen).total_seconds()>4:
        first_seen = None


    if capture_gap > 3:
        while True:
            time.sleep(0.04)
            frame = frame_stream.copy()
            video_buffer.append(frame)

            cv2.imshow('Live', frame)
            key = cv2.waitKey(1) & 0xFF

            if person_captured.buf[0] == 1:
                last_seen = datetime.now()

            if (datetime.now() - last_seen).total_seconds() > 30:
                save_video(video_buffer, DIR, FPS, H, W)

                first_seen = None
                last_seen = None
                capture_gap = 0

                cv2.destroyAllWindows()
                break
