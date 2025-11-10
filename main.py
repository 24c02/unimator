import socket
import json
import importlib
import time
from typing import Optional
from rpi5_ws2812.ws2812 import WS2812SpiDriver, Color


class LEDDaemon:
    def __init__(self, led_count: int = 100, spi_bus: int = 0, spi_device: int = 0, 
                 port: int = 9999, fps: int = 60):
        self.led_count = led_count
        self.fps = fps
        self.frame_time = 1.0 / fps
        
        self.strip = WS2812SpiDriver(
            spi_bus=spi_bus, 
            spi_device=spi_device, 
            led_count=led_count
        ).get_strip()
        
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("127.0.0.1", port))
        self.sock.settimeout(0.001)
        
        self.current_generator = None
        self.is_looping = False
        self.current_animation_class = None
        self.current_params = {}
        self.current_speed = 1.0
        
        self.previous_animation_class = None
        self.previous_params = {}
        self.previous_speed = 1.0
        
        self.speed_accumulator = 0.0
        
        print(f"LED daemon listening on UDP port {port}")
        print(f"LED count: {led_count}, FPS: {fps}")
    
    def load_animation(self, name: str, params: dict):
        try:
            module = importlib.import_module(f"animations.{name.lower()}")
            importlib.reload(module)
            
            class_name = name.capitalize()
            animation_class = getattr(module, class_name)
            animation = animation_class(self.strip, self.led_count, **params)
            
            self.current_animation_class = animation_class
            self.current_params = params
            self.current_generator = animation.update()
        except Exception as e:
            print(f"Failed to load animation '{name}': {e}")
    
    def process_command(self, data: bytes):
        try:
            cmd = json.loads(data.decode('utf-8'))
            animation_name = cmd.get("animation")
            new_loop = cmd.get("loop", False)
            params = cmd.get("params", {})
            speed = cmd.get("speed", 1.0)
            
            print(f"Command: {animation_name} (loop={new_loop}, speed={speed}, params={params})")
            
            if not new_loop and self.current_generator and self.is_looping:
                self.previous_animation_class = self.current_animation_class
                self.previous_params = self.current_params
                self.previous_speed = self.current_speed
                print(f"Saving previous animation to restore after oneshot")
            elif new_loop:
                self.previous_animation_class = None
                self.previous_params = {}
                self.previous_speed = 1.0
            
            self.is_looping = new_loop
            self.current_speed = speed
            self.speed_accumulator = 0.0
            self.load_animation(animation_name, params)
        except Exception as e:
            print(f"Error processing command: {e}")
    
    def run(self):
        try:
            while True:
                frame_start = time.time()
                
                try:
                    data, addr = self.sock.recvfrom(1024)
                    self.process_command(data)
                except socket.timeout:
                    pass
                
                if self.current_generator:
                    self.speed_accumulator += self.current_speed
                    
                    while self.speed_accumulator >= 1.0:
                        self.speed_accumulator -= 1.0
                        
                        try:
                            next(self.current_generator)
                        except StopIteration:
                            if self.is_looping:
                                animation = self.current_animation_class(
                                    self.strip, self.led_count, **self.current_params
                                )
                                self.current_generator = animation.update()
                                self.speed_accumulator = 0.0
                            elif self.previous_animation_class:
                                print(f"Restoring previous animation")
                                self.current_animation_class = self.previous_animation_class
                                self.current_params = self.previous_params
                                self.current_speed = self.previous_speed
                                self.is_looping = True
                                animation = self.current_animation_class(
                                    self.strip, self.led_count, **self.current_params
                                )
                                self.current_generator = animation.update()
                                self.previous_animation_class = None
                                self.previous_params = {}
                                self.previous_speed = 1.0
                                self.speed_accumulator = 0.0
                            else:
                                self.strip.set_all_pixels(Color(0, 0, 0))
                                self.strip.show()
                                self.current_generator = None
                                self.speed_accumulator = 0.0
                            break
                
                elapsed = time.time() - frame_start
                sleep_time = max(0, self.frame_time - elapsed)
                time.sleep(sleep_time)
        
        except KeyboardInterrupt:
            print("\nShutting down...")
            self.strip.set_all_pixels(Color(0, 0, 0))
            self.strip.show()
            self.sock.close()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="WS2812 LED animation daemon")
    parser.add_argument("--led-count", type=int, default=60, help="Number of LEDs (default: 60)")
    parser.add_argument("--spi-bus", type=int, default=0, help="SPI bus number (default: 0)")
    parser.add_argument("--spi-device", type=int, default=0, help="SPI device number (default: 0)")
    parser.add_argument("--port", type=int, default=9999, help="UDP port to listen on (default: 9999)")
    parser.add_argument("--fps", type=int, default=60, help="Animation frame rate (default: 60)")
    
    args = parser.parse_args()
    
    daemon = LEDDaemon(
        led_count=args.led_count,
        spi_bus=args.spi_bus,
        spi_device=args.spi_device,
        port=args.port,
        fps=args.fps
    )
    daemon.run()


if __name__ == "__main__":
    main()
