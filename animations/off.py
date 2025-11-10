from rpi5_ws2812.ws2812 import Color
from .base import Animation


class Off(Animation):
    def update(self):
        self.strip.set_all_pixels(Color(0, 0, 0))
        self.strip.show()
        while True:
            yield
