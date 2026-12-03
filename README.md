# Custom shutter sound research for the Sony α7C

**English** · [简体中文](README.zh-CN.md)

Can the original Sony α7C (ILCE-7C, firmware 2.00) play a custom sound through its speaker on the first full press of the shutter button in silent, single-shot mode? We verified full-press detection on the desktop. In a separate, controlled replay of the same firmware, the complete encoded sample reached the simulated audio device. The open question is how the camera’s running sound service can receive, retain and select that sample during shooting.

**Research is archived. On-camera tests to date: 0.** The public archive contains runnable desktop tests, source code and offline evidence. The original recording, Sony firmware, compiled ARM artifacts and camera installer are excluded. [Evidence index](evidence/README.md) · [Findings and criteria for resuming research (in Chinese)](docs/findings.md)

## Run the desktop button tests

From the repository root, run the following command with Python 3.11 or later. The tests use only the standard library. They generate button events and record requests in memory, so they run without a camera or speaker.

```sh
python -B tools/test_a7c_200_full_press.py
```

A successful run ends with `Ran 7 tests` and `OK`. One test checks all 4,096 six-event sequences made up of press and release events for the half-press and full-press switches. If the button starts released, each new full press produces one request while the queue has room. If the button starts held or its state is unknown, the observer waits for a valid release before accepting a press. [Tests](tools/test_a7c_200_full_press.py) · [Full-press detection](tools/a7c_200_full_press.py)

The early desktop model accepts another press after release. While the receiver is busy, requests can wait up to the configured queue capacity. Further requests are dropped when the queue is full. The later design for a first camera trial limits playback to once per module load. A full press records the photographer’s input. Exposure completion and saving a photo to the card require separate evidence. [Desktop worker](tools/a7c_200_desktop_player.py)

The desktop tests generate a 2,752-byte synthetic tone in memory and check its length and identity. The firmware replay used a separate 23,808-byte encoded Ciallo sample. The two samples have different hashes and serve different tests. [Synthetic tone generator](tools/a7c_test_tone.py) · [Sample checks](tools/a7c_200_desktop.py)

## C components

- **Mode check.** The C code reads state supplied by the host. Nine desktop cases cover conditions including a failed read, a mode change during a read and a missing provider. Safe access to these values on a physical camera remains unverified. [Source](native/mode.c) · [Run the C tests](native/README.md)
- **Resident shutter-button observer.** In the integration build, the ARM observer drops new full-press events while a request is pending or playback is in progress. A desktop check cross-compiles the observer and verifies that the resulting object contains the complete synthetic sample. [Source and build check](button/README.md)

## Upstream references

These are the public revisions used in the research. The ZV-E10 plugin provides a comparison for sound selection on a different model. Look Picker documents its own UI running on the α7C. Playback of a custom sample during shooting on the α7C remains unverified.

| Project | Revision | Use in this research |
|---|---|---|
| ZVE10-Plugin | [`b5ebe44`](https://github.com/nolan2628/ZVE10-Plugin/tree/b5ebe44b5b0c2fb500187f883eaa6e5e5bfea47e) | Compared sound slots and playback requests on the ZV-E10. |
| a7c-look-picker | [`343c619`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/343c6199e038d5127783c5ccd3e2f59714fd318c) | Examined the UI runtime on the original α7C. Later module comparisons used [`2939bbc`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/2939bbc2ef63a421952d7633959fbd9275291af8). |
| bionz-x-research | [`4c855a4`](https://github.com/ivica00/bionz-x-research/tree/4c855a4330ab3b86da7a35988d92831e57c91373) | Referenced offline analysis methods for the BIONZ X platform. |

The original code in this repository has no specified license. Each upstream project has its own license. [ZVE10-Plugin license](https://github.com/nolan2628/ZVE10-Plugin/blob/b5ebe44b5b0c2fb500187f883eaa6e5e5bfea47e/LICENSE) · [Look Picker license](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/blob/2939bbc2ef63a421952d7633959fbd9275291af8/LICENSE) · [bionz-x-research license](https://github.com/ivica00/bionz-x-research/blob/4c855a4330ab3b86da7a35988d92831e57c91373/LICENSE)
