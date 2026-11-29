"""Write a 3D LUT that maps PQ (SMPTE 2084) BT.2020 RGB to SDR BT.709 RGB.

SDR reference white is 203 nits (ITU-R BT.2408). Highlights above it roll off softly.
The recording is an HDR screen capture, and this ffmpeg build has no zscale.
"""

import sys

M1, M2, C1, C2, C3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
WHITE = 203.0
BT2020_TO_709 = [
    [1.6605, -0.5876, -0.0728],
    [-0.1246, 1.1329, -0.0083],
    [-0.0182, -0.1006, 1.1187],
]


def pq_to_nits(v: float) -> float:
    p = v ** (1 / M2)
    return 10000 * (max(p - C1, 0) / (C2 - C3 * p)) ** (1 / M1)


def rolloff(x: float) -> float:
    knee = 0.8
    return x if x <= knee else knee + (1 - knee) * (1 - 1 / (1 + (x - knee) / (1 - knee)))


def srgb(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055


def main(path: str, size: int = 33) -> None:
    with open(path, "w") as f:
        f.write(f"LUT_3D_SIZE {size}\n")
        for b in range(size):
            for g in range(size):
                for r in range(size):
                    lin = [pq_to_nits(c / (size - 1)) / WHITE for c in (r, g, b)]
                    out = [rolloff(max(sum(m * c for m, c in zip(row, lin)), 0.0)) for row in BT2020_TO_709]
                    f.write(" ".join(f"{srgb(c):.6f}" for c in out) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
