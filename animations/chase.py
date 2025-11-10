from rpi5_ws2812.ws2812 import Color
from .base import Animation


class Chase(Animation):
    def update(self):
        color = self.params.get("color", [255, 100, 0])
        tail_length = self.params.get("tail", 5)
        
        while True:
            for pos in range(self.led_count + tail_length):
                self.strip.set_all_pixels(Color(0, 0, 0))
                
                for i in range(tail_length):
                    led_pos = pos - i
                    if 0 <= led_pos < self.led_count:
                        brightness = 1.0 - (i / tail_length)
                        r = int(color[0] * brightness)
                        g = int(color[1] * brightness)
                        b = int(color[2] * brightness)
                        self.strip.set_pixel_color(led_pos, Color(r, g, b))
                
                self.strip.show()
                yield
