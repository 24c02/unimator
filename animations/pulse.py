import math
from rpi5_ws2812.ws2812 import Color
from .base import Animation


class Pulse(Animation):
    def update(self):
        color = self.params.get("color", [255, 0, 0])
        speed = self.params.get("speed", 0.05)
        frame = 0
        
        while True:
            brightness = (math.sin(frame * speed) + 1) / 2
            r = int(color[0] * brightness)
            g = int(color[1] * brightness)
            b = int(color[2] * brightness)
            
            self.strip.set_all_pixels(Color(r, g, b))
            self.strip.show()
            frame += 1
            yield
