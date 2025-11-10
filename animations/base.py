from abc import ABC, abstractmethod


class Animation(ABC):
    def __init__(self, strip, led_count: int, **kwargs):
        self.strip = strip
        self.led_count = led_count
        self.params = kwargs
    
    @abstractmethod
    def update(self):
        """
        Generator that yields after each frame.
        Stops when oneshot animation completes (optional).
        """
        pass
