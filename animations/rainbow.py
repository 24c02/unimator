from rpi5_ws2812.ws2812 import Color
from .base import Animation


class Rainbow(Animation):
    def update(self):
        speed = self.params.get("speed", 0.1)
        frame = 0
        
        while True:
            for i in range(self.led_count):
                hue = (i / self.led_count + frame * speed) % 1.0
                r, g, b = self._hsv_to_rgb(hue, 1.0, 1.0)
                self.strip.set_pixel_color(i, Color(r, g, b))
            
            self.strip.show()
            frame += 1
            yield
    
    @staticmethod
    def _hsv_to_rgb(h, s, v):
        i = int(h * 6.0)
        f = (h * 6.0) - i
        p = v * (1.0 - s)
        q = v * (1.0 - s * f)
        t = v * (1.0 - s * (1.0 - f))
        i = i % 6
        
        if i == 0: return int(v*255), int(t*255), int(p*255)
        if i == 1: return int(q*255), int(v*255), int(p*255)
        if i == 2: return int(p*255), int(v*255), int(t*255)
        if i == 3: return int(p*255), int(q*255), int(v*255)
        if i == 4: return int(t*255), int(p*255), int(v*255)
        if i == 5: return int(v*255), int(p*255), int(q*255)
