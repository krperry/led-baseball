"""Makes assets/icon.ico: a baseball diamond with red lights on the bases.

    uv run make_icon.py
"""
import io
import struct
from pathlib import Path

import pygame

SIZES = (16, 32, 48, 256)


def draw():
    big = pygame.Surface((1024, 1024), pygame.SRCALPHA)
    pygame.draw.rect(big, (30, 104, 40), (0, 0, 1024, 1024),
                     border_radius=180)
    corners = ((512, 850), (850, 512), (512, 174), (174, 512))
    pygame.draw.polygon(big, (12, 8, 10), corners)
    pygame.draw.polygon(big, (244, 244, 240), corners, 36)
    for corner in corners:
        pygame.draw.circle(big, (12, 8, 10), corner, 120)
        pygame.draw.circle(big, (255, 44, 56), corner, 96)
    return big


def main():
    pictures = []
    for size in SIZES:
        file = io.BytesIO()
        pygame.image.save(pygame.transform.smoothscale(draw(), (size, size)),
                          file, "icon.png")
        pictures.append(file.getvalue())
    # An icon file is a short list of sizes followed by the PNG pictures.
    data = struct.pack("<HHH", 0, 1, len(SIZES))
    start = len(data) + 16 * len(SIZES)
    for size, picture in zip(SIZES, pictures):
        data += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32,
                            len(picture), start)
        start += len(picture)
    path = Path(__file__).parent / "assets" / "icon.ico"
    path.write_bytes(data + b"".join(pictures))
    print(path)


if __name__ == "__main__":
    main()
