from rpi5_ws2812.ws2812 import Color
from .base import Animation


class Flash(Animation):
    def update(self):
        color = self.params.get("color", [255, 255, 255])
        duration = self.params.get("duration", 10)
        
        for _ in range(duration):
            self.strip.set_all_pixels(Color(*color))
            self.strip.show()
            yield
        
        for _ in range(duration):
            self.strip.set_all_pixels(Color(0, 0, 0))
            self.strip.show()
            yield
