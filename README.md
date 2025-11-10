# unimator

WS2812 LED animation daemon for Raspberry Pi 5, controlled via UDP from Godot (or any game engine?).

## Setup

### Enable SPI on Raspberry Pi
```bash
# Enable SPI interface
sudo raspi-config
# Navigate to: Interface Options -> SPI -> Enable

# Add your user to the spi group
sudo usermod -a -G spi,gpio $USER

# Reboot to apply changes
sudo reboot
```

### Install and Run
```bash
# Install dependencies
pip install rpi5-ws2812

# Run daemon (on Raspberry Pi 5)
python main.py --led-count 100

# All options:
# --led-count N      Number of LEDs (default: 100)
# --spi-bus N        SPI bus number (default: 0)
# --spi-device N     SPI device number (default: 0)
# --port N           UDP port (default: 9999)
# --fps N            Frame rate (default: 60)
```

### systemd service?
```bash
# Edit unimator.service and update paths/user/led-count as needed
# Then install:
sudo cp unimator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable unimator
sudo systemctl start unimator

# Check status
sudo systemctl status unimator

# View logs
journalctl -u unimator -f
```

## Usage

**Testing**: Use [trigger.py](trigger.py) to test animations:
```bash
python trigger.py rainbow --loop --speed 2.0
python trigger.py flash --params '{"color": [255, 0, 0], "duration": 20}'
python trigger.py chase --loop --speed 0.5 --params '{"tail": 10}'
```

**From Godot**: See [godot_example.gd](godot_example.gd) for GDScript examples.

**Command format** (JSON over UDP to `127.0.0.1:9999`):
```json
{
  "animation": "rainbow",
  "loop": true,
  "speed": 2.0,
  "params": {}
}
```

- `animation`: Animation name (required)
- `loop`: Loop continuously (default: false)
- `speed`: Animation speed multiplier - 2.0 = 2x faster, 0.5 = half speed (default: 1.0)
- `params`: Animation-specific parameters (default: {})

## Creating Custom Animations

1. Create a new file in `animations/` (e.g., `animations/sparkle.py`)
2. Extend `Animation` and implement `update()` as a generator:

```python
from rpi5_ws2812.ws2812 import Color
from .base import Animation
import random

class Sparkle(Animation):
    def update(self):
        while True:
            i = random.randint(0, self.led_count - 1)
            self.strip.set_pixel_color(i, Color(255, 255, 255))
            self.strip.show()
            yield
            self.strip.set_pixel_color(i, Color(0, 0, 0))
            self.strip.show()
            yield
```

3. Trigger from Godot: `trigger_animation("sparkle", true, {})`

For oneshot animations, just stop yielding when done (see [flash.py](animations/flash.py)).

## Built-in Animations

### **rainbow**
Scrolling rainbow effect across all LEDs
- `speed` (float, default: 0.1): Animation speed multiplier

### **pulse**
Breathing/pulsing color effect using sine wave
- `color` (array, default: [255, 0, 0]): RGB color array
- `speed` (float, default: 0.05): Pulse speed multiplier

### **flash**
Quick flash on and fade to black (oneshot)
- `color` (array, default: [255, 255, 255]): RGB color array
- `duration` (int, default: 10): Frames to hold on/off

### **chase**
Light with fading tail running across the strip
- `color` (array, default: [255, 100, 0]): RGB color array
- `tail` (int, default: 5): Length of the fading tail

### **solid**
Solid color across all LEDs
- `color` (array, default: [255, 255, 255]): RGB color array
- `duration` (int, optional): Number of frames (omit or set to None for loop mode)

### **off**
Turns all LEDs off (loop this to keep them off)
