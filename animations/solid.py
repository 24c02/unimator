from rpi5_ws2812.ws2812 import Color
from .base import Animation


class Solid(Animation):
    def update(self):
        color = self.params.get("color", [255, 255, 255])
        duration = self.params.get("duration", None)
        
        self.strip.set_all_pixels(Color(*color))
        self.strip.show()
        
        if duration is None:
            while True:
                yield
        else:
            for _ in range(duration):
                yield
