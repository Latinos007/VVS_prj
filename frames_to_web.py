from flask import Flask, Response, render_template, request
import cv2
import numpy as np
from multiprocessing import shared_memory

# shared memory
H, W = 480, 640
shmv = shared_memory.SharedMemory('video_buffer')
frame_buffer = np.ndarray((H, W, 3), dtype=np.uint8, buffer=shmv.buf)

shmt = shared_memory.SharedMemory('target', create=True, size=1)

TARGETS = {0: 'person',
           15: 'cat',
           16: 'dog',
           39: 'bottle',
           41: 'cup',
           47: 'apple',
           63: 'laptop',
           64: 'mouse',
           67: 'cell phone'}


def frames_stream():
    while True:
        frame = frame_buffer.copy()

        frame = cv2.imencode('.jpg', frame)[1].tobytes()  # перевод в jpg и потом в байтовое представление

        yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


def set_target(target):
    shmt.buf[0] = target
    pass


app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html', target=TARGETS[shmt.buf[0]])


@app.route('/video')
def video():
    return Response(frames_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/choose_target', methods=["POST"])
def choose_target():
    print([x for x in request.form.values()])
    set_target(int([x for x in request.form.values()][0]))
    return index()


if __name__ == "__main__":
    app.run(host="192.168.0.111", port=11200, debug=False)

shmt.close()
