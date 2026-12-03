# Resident shutter-button observer

**English** · [简体中文](README.zh-CN.md)

`resident.c` and `resident.h` contain the ARM C implementation used in the experiments. The host supplies the camera's input object. In the integration build, one atomic word tracks whether the shutter button is held fully down (S2), a request is pending, or playback is in progress. Repeated press events while S2 is held produce no additional request. A new full press is dropped while a request is pending or playing. The host manages the input object's lifetime, supplies the initial button state, reports playback completion, and disables the observer when needed.

From the repository root, run the build check with Python 3 and Zig 0.13.0. If Zig is on your PATH, omit the last argument.

```text
python -B button/check_arm.py /path/to/zig
```

The script generates the project's synthetic triangle wave in a temporary directory and cross-compiles the integration build. It checks that the result is a relocatable ARM ELF object and contains the complete test sample, then removes the temporary files. Runtime resolution of Sony's symbols, playback through the camera speaker, and saving a photo to the memory card still need separate evidence.
