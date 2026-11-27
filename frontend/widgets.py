import cv2

from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.uix.image import Image


class CameraWidget(Image):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        self.capture = None
        self.camera_event = None


    def start_camera(self):

        self.capture = cv2.VideoCapture(0)

        if not self.capture.isOpened():

            print("Camera could not be opened")

            return


        self.camera_event = Clock.schedule_interval(
            self.update_camera,
            1.0 / 30.0
        )

        print("Camera Started")


    def update_camera(self, dt):

        if self.capture is None:

            return


        ret, frame = self.capture.read()

        if not ret:

            print("Could not read camera frame")

            return


        frame = cv2.flip(frame, 1)

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )


        texture = Texture.create(
            size=(
                frame.shape[1],
                frame.shape[0]
            ),
            colorfmt="rgb"
        )


        texture.blit_buffer(
            frame.tobytes(),
            colorfmt="rgb",
            bufferfmt="ubyte"
        )


        texture.flip_vertical()

        self.texture = texture


    def stop_camera(self):

        if self.camera_event:

            self.camera_event.cancel()

            self.camera_event = None


        if self.capture:

            self.capture.release()

            self.capture = None


        self.texture = None

        print("Camera Stopped")