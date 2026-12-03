# Custom shutter sound research for the Sony α7C

**English** · [简体中文](README.zh-CN.md) · [Run the checks](#run-the-desktop-button-tests) · [Help wanted](#help-wanted)

This project studies custom shutter feedback on the original Sony α7C (ILCE-7C, firmware 2.00). The goal is to play a short clip on the first full press in silent single-shot mode. We verified button handling on the desktop. In a separate firmware replay, the simulated audio device received all 23,808 encoded bytes of the Ciallo clip, with a matching SHA-256.

Research is paused at the handoff to the running sound service. All results to date are offline. Start with the [research findings](docs/findings.md) for the experiments and the [evidence index](evidence/README.md) for their original transcripts and hashes.

## Help wanted

**How does the shooting UI select the same custom sound that the service accepted?** In the firmware 2.00 replay, the receiver retained the sample, but neither lookup method selected it from the 67-entry factory catalog. We welcome leads from developers familiar with Sony BIONZ X, embedded audio, or α7C firmware.

A trace or source reference that identifies the receiver, the owner of the file or buffer after the call returns, and the resource selected by the UI would let someone test that missing step. For the alternative startup catalog, the open questions are when the file becomes visible to the service and how to restore the original selection if the plugin cannot start. Include the firmware build and distinguish observed data from values supplied by a test harness. Research leads are welcome in [Issues](https://github.com/binbin0227/a7c-shutter-sound-research/issues), and small offline reproducers using synthetic samples are welcome as [pull requests](https://github.com/binbin0227/a7c-shutter-sound-research/pulls).

## Run the desktop button tests

From the repository root, run the following command with Python 3.11 or later. The tests use only the standard library. They generate button events and record requests in memory, so they run without a camera or speaker.

```sh
python -B tools/test_a7c_200_full_press.py
```

A successful run ends with `Ran 7 tests` and `OK`. If the button starts released, each new full press produces one request while the queue has room. If the button starts held or its state is unknown, the observer waits for a valid release. A full press establishes button input only. Exposure completion and saving a photo require separate evidence. [Tests](tools/test_a7c_200_full_press.py) · [Full-press detection](tools/a7c_200_full_press.py)

The desktop worker has a bounded queue. The ARM integration build drops new presses while a request is pending or playing. The later design for a first camera trial allows one playback per module load. [Desktop worker](tools/a7c_200_desktop_player.py) · [ARM observer](button/resident.c)

## Reproducing the public checks

These checks ran from a clean checkout on Windows 11 x86-64 with CPython 3.12.14 and Zig 0.13.0. They use generated data and run entirely on the computer.

| Check | Requirements and instructions | Observed result |
|---|---|---|
| Shutter-button handling | Python 3.11+ (standard library). Run the command above. | 7/7 tests passed, including all 4,096 six-event sequences of half-press and full-press switch changes. |
| Silent single-shot mode | C11 compiler. [Windows and Unix build commands](native/README.md) | 9/9 cases passed with the desktop host supplying mode and revision values. |
| ARM button observer | Python and Zig **0.13.0**. [Cross-compilation check](button/README.md) | Produced a little-endian, relocatable ELF32 ARM object containing one complete 2,752-byte synthetic sample. |

The 23,808-byte firmware replay is available here as a recorded result. It used inputs outside the public checkout. [Transcript and sample hashes](evidence/a7c-200-ciallo.txt)

## Upstream references

These are the public revisions used in the research. The ZV-E10 plugin provides a comparison for sound selection on a different model. Look Picker documents its own UI running on the α7C. Playback of a custom sample during shooting on the α7C remains unverified.

| Project | Revision | Use in this research |
|---|---|---|
| ZVE10-Plugin | [`b5ebe44`](https://github.com/nolan2628/ZVE10-Plugin/tree/b5ebe44b5b0c2fb500187f883eaa6e5e5bfea47e) | Compared sound slots and playback requests on the ZV-E10. |
| a7c-look-picker | [`343c619`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/343c6199e038d5127783c5ccd3e2f59714fd318c) | Examined the UI runtime on the original α7C. Later module comparisons used [`2939bbc`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/2939bbc2ef63a421952d7633959fbd9275291af8). |
| bionz-x-research | [`4c855a4`](https://github.com/ivica00/bionz-x-research/tree/4c855a4330ab3b86da7a35988d92831e57c91373) | Referenced offline analysis methods for the BIONZ X platform. |

## License

The project's original Python and C source and tests are available under the BSD 2-Clause License. The licensing notes identify the source files covered and the terms of the three upstream projects. [License](LICENSE) · [Source provenance and upstream licenses](docs/licensing.md)
