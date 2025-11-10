#!/usr/bin/env python3
import socket
import json
import sys
import argparse


def send_command(animation: str, loop: bool = False, params: dict = None, speed: float = 1.0, port: int = 9999):
    command = {
        "animation": animation,
        "loop": loop,
        "speed": speed,
        "params": params or {}
    }
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    message = json.dumps(command).encode('utf-8')
    sock.sendto(message, ("127.0.0.1", port))
    sock.close()
    
    print(f"Sent: {command}")


def main():
    parser = argparse.ArgumentParser(description="Trigger LED animations via UDP")
    parser.add_argument("animation", help="Animation name (rainbow, pulse, flash, chase)")
    parser.add_argument("--loop", action="store_true", help="Loop the animation")
    parser.add_argument("--speed", type=float, default=1.0, help="Animation speed multiplier (default: 1.0)")
    parser.add_argument("--params", type=str, help='Parameters as JSON, e.g. \'{"color": [255, 0, 0]}\'')
    parser.add_argument("--port", type=int, default=9999, help="UDP port (default: 9999)")
    
    args = parser.parse_args()
    
    params = {}
    if args.params:
        try:
            params = json.loads(args.params)
        except json.JSONDecodeError as e:
            print(f"Error parsing params JSON: {e}")
            sys.exit(1)
    
    send_command(args.animation, args.loop, params, args.speed, args.port)


if __name__ == "__main__":
    main()
