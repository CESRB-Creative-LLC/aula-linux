# SPDX-License-Identifier: GPL-3.0-or-later
# Protocol adapted from livvaa/AulaToolkit
# https://github.com/livvaa/AulaToolkit

import hid
import time
import struct
import argparse
from datetime import datetime
from PIL import Image, ImageOps, ImageSequence

VID = 0x0c45
PID = 0x800a
WIDTH = 135
HEIGHT = 240
CHUNK = 4096

def open_port(interface):
    matches = [
        d for d in hid.enumerate(VID, PID)
        if d["interface_number"] == interface
    ]
    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one device on interface {interface}"
        )
    device = hid.device()
    device.open_path(matches[0]["path"])
    return device

def feature(device, payload):
    for attempt in range(2):
        time.sleep(0.035)
        sent = device.send_feature_report(b'\x00' + payload)
        if sent != 65:
            raise RuntimeError(f"Short feature write: {sent}")
        time.sleep(0.035)
        response = bytes(device.get_feature_report(0, 65))
        if len(response) != 65:
            raise RuntimeError("Invalid feature response")
        body = response[1:]
        print("Response:", body[:10].hex(" "))
        if body[1] == payload[1] and body[3] == 255:
            continue
        return body
    raise RuntimeError("Device rejected command")

def command(device, op, slot=0, count=0):
    payload = bytearray(64)
    payload[0:3] = bytes([4, op, slot])
    struct.pack_into("<H", payload, 8, count)
    return feature(device, payload)

def encode_image(filename):
    frames = []
    delays = []

    with Image.open(filename) as image:
        for frame in ImageSequence.Iterator(image):
            if len(frames) >= 141:
                break

            duration = frame.info.get("duration", 100)
            delays.append(max(15, min(250, int(duration / 2 + 0.5))))

            rgb = ImageOps.fit(
                frame.convert("RGB"),
                (WIDTH, HEIGHT)
            )

            pixels = bytearray()
            for r, g, b in rgb.getdata():
                value = (
                    ((r & 248) << 8)
                    | ((g & 252) << 3)
                    | (b >> 3)
                )
                pixels.extend(struct.pack("<H", value))

            frames.append(pixels)

    header = bytearray([255] * 256)
    header[0] = len(frames)
    header[1:1 + len(delays)] = bytes(delays)

    data = header + b"".join(frames)
    data.extend(b"\xff" * (-len(data) % CHUNK))

    print(f"Frames: {len(frames)}")
    print(f"Resolution: {WIDTH}x{HEIGHT}")
    print(f"Chunks: {len(data) // CHUNK}")
    return data

def upload(data):
    control = open_port(3)
    screen = None
    try:
        screen = open_port(2)
        chunks = len(data) // CHUNK
        command(control, 0x18)
        command(control, 0x72, 1, chunks)

        for i in range(chunks):
            packet = data[i * CHUNK:(i + 1) * CHUNK]
            while screen.read(64, 1):
                pass
            sent = screen.write(b"\x00" + packet)
            if sent != CHUNK + 1:
                raise RuntimeError(f"Short screen write: {sent}")
            ack = screen.read(64, 300)
            if not ack:
                print(f"\nNo response for chunk {i + 1}")
            print(
                f"\rUploading: {(i + 1) * 100 // chunks}%",
                end="", flush=True
            )

        command(control, 0x02)
        print("\nTransfer finished. Check the keyboard screen.")
    finally:
        if screen:
            screen.close()
        control.close()

def sync_clock():
    device = open_port(3)
    try:
        now = datetime.now()
        payload = bytearray(64)
        payload[:11] = bytes([
            0, 1, 0x5a, now.year % 100,
            now.month, now.day, now.hour,
            now.minute, now.second, 0,
            (now.weekday() + 1) % 7
        ])
        payload[62:64] = b"\xaa\x55"
        command(device, 0x18)
        command(device, 0x28, 0, 1)
        feature(device, payload)
        command(device, 0x02)
        print("Clock synchronization sent:", now)
    finally:
        device.close()

parser = argparse.ArgumentParser()
parser.add_argument("image", nargs="?")
parser.add_argument("--scan", action="store_true")
parser.add_argument("--upload", action="store_true")
parser.add_argument("--sync-clock", action="store_true")
args = parser.parse_args()

if args.scan:
    for device in hid.enumerate(VID, PID):
        print(device["interface_number"], device["path"])
elif args.sync_clock:
    sync_clock()
elif args.image:
    data = encode_image(args.image)
    if args.upload:
        upload(data)
    else:
        print("Dry run complete. Nothing written.")
else:
    parser.print_help()
