"""Project-generated short sample shared by desktop and firmware replay."""
TONE_SHA = "bc4150d986c291a2b69556fb6920defd0c615b8a77c7ab83698b6689fb3267fb"


def custom_tone():
    # 86 blocks, each with a zero shift and 31 signed 8-bit sample values.
    # A low-amplitude 24-sample-period triangle plus a short fade at each end.
    out = bytearray()
    samples = 86 * 31
    for i in range(samples):
        if i % 31 == 0:
            out.append(0)
        triangle = 12 - 2 * abs(i % 24 - 12)
        value = triangle * min(i, samples - 1 - i, 48) // 12
        out.append(value & 0xff)
    return bytes(out)
