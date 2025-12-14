import serial

class CameraHolder:
    def __init__(self, comport, baud):
        self.ser = serial.Serial(comport, baud, dsrdtr=True)

    def setAngle(self, side, updown):
        msg = f"#{side},{updown}."
        self.ser.write(msg.encode("utf-8"))
