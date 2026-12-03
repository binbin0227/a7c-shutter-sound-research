# Offline evidence index

**English** · [简体中文](README.zh-CN.md)

These ten transcripts come from the archived study of firmware 2.00 for the first-generation Sony α7C (ILCE-7C). Each is a byte-for-byte copy of the original Git blob, including its LF line endings. The files contain text and sample digests. The experiments used different firmware entry points and different desktop stand-ins. None recorded Ciallo playing on a physical camera after the first full press.

| Record | Observation | Limits |
|---|---|---|
| [Ciallo sample and driver submission](a7c-200-ciallo.txt) | One full press triggered one plugin request. The SHA-256 of the 23,808 bytes selected by the emulated device matched the encoded sample. The input lasted 0.960 s, or 0.961 s after padding in the reference decoder. | The desktop bridge supplied a virtual file, a memory grant, and the device completion signal. Camera speaker output and latency remain unmeasured. |
| [UI and shutter-button comparison](a7c-200-first-ui.txt) | With the same 15 input frames, the trimmed UI opened and wrote no logs and issued no LUT requests. It registered one listener on successful initialization and none when thread creation failed. In both cases the stock callback counts matched the baseline at 6 for a half press, 8 for a full press, and 10 for two rapid presses. | The desktop host supplied neither a mode provider nor an audio service. Both UI builds recorded zero playback starts. |
| [Reading the mode widgets](a7c-200-look-widget-binding.txt) | A stock control's parent object delivered the silent-shutter setting. The drive-mode query returned integer zero both before initialization and after single-shot mode was confirmed. Neither query delivered a value on any of the three parent types used by Look (zero of six). | These interfaces give the trial UI no way to confirm single-shot mode from zero alone. Other host interfaces remain possible. |
| [Sound catalog entries on both models](a7c-200-zve10-sound-catalog.txt) | All 21 candidate IDs listed in the ZV-E10 source exist in the A7C factory catalog. All are of type `APP` with the literal filename `None`. | This static comparison covers the catalog entries. Runtime ownership, write access, and playback remain untested. |
| [Reading the file for catalog row 0x12](a7c-200-candidate-source-chain.txt) | Application sound ID 19 maps to row `0x12`. The factory row never opened the sample. After the desktop supplied a filename in an in-memory manifest, the reader returned 23,808 bytes with the sample's hash. Replacing the file with different data of the same length changed the hash. | The desktop connected the firmware functions and supplied the in-memory file view. This test covered file reading. Live resource binding, device submission, and recovery after power loss remain open. |
| [Self-timer sound request](a7c-200-selftimer-payload.txt) | The self-timer entry point examined selected sound ID 14. The event owns three integers copied by value (sound ID, repeat count, and interval). | This client and its downstream request carried no sample, filename, or right to use a buffer. |
| [UI playback request and source selection](a7c-200-sound-request-source.txt) | The UI message follows service paths `0x6005` and `0x6006` to use the resource ID selected by the catalog. A separate internal sequence, `0x6003`, reads three integers. | Static control flow leaves open whether row `0x12` is bound to a custom source in the running service. The study did not observe successful playback from this UI request. |
| [Resource selection after registration](a7c-200-native-sound-handoff.txt) | With a simulated memory grant, the receiver retained the registered resource. Neither of two lookups selected it for any of the 67 factory rows. In a separate, preconfigured catalog, the emulated device selected the complete sample after successful registration. When registration was rejected, a START request was still sent and the device recorded zero starts. | The preconfigured case began at the internal `0x6003` sequence. Whether Look UI can select that resource through `0x6005` remains open. |
| [Initialization after a manifest parse error](a7c-200-catalog-init-result.txt) | Static control flow shows that if error handling returns normally, the initializer still marks the catalog as initialized. Re-entry then skips parsing. | The missing-file branch, error message delivery, service readiness, photo storage, and cold-start behavior were not established. |
| [Manifest storage and recovery after power loss](a7c-200-catalog-recovery.txt) | The firmware's mount configuration places `/tmp` on internal flash. The packaged root image contains an empty `/mnt` directory, and its mount table identifies no backing device for that path. | The runtime medium, write permissions, and persistence of `/mnt` remain unknown. Reload after power loss, recovery of normal shooting, and saving to the card have not been tested on a camera. |

## SHA-256 of the transcripts

The digests below cover each complete text file. Digests inside the transcripts identify samples, modules, or firmware used in individual experiments. Run `Get-FileHash -Algorithm SHA256 *.txt` in this directory with PowerShell to verify the transcripts.

```text
38292de8d7fe3ee875deb9f1dec25d836bf36d6ba3fb3c499542fe757dba2595  a7c-200-ciallo.txt
28a3543ebbbb94d7b6b811ddf793df5d7d59916e4872c337c1962aefcdccffe1  a7c-200-first-ui.txt
1f1ab3f90b9faab21814c3abe15ca416b08d5942cd953ba65cc219067ff9cbbe  a7c-200-look-widget-binding.txt
4626f422c7e61d687d5b914279d70aac9c680dc7321137c8404de5cfe95e5570  a7c-200-zve10-sound-catalog.txt
69b0b67deb41eaa991b5b2e3dd4ae2d4c8d1332f979e5aee8b29a863eec2d22e  a7c-200-candidate-source-chain.txt
a475f851695da3342150151ae4e5e78df7e970b59ecf900062bdba6ba5b29a9f  a7c-200-selftimer-payload.txt
bbe4d185c1d39b7d361b2a8d095a70f4a3a6035c04c02d6cd22ea159afecfa28  a7c-200-sound-request-source.txt
1b4dc05cc3e650458e05143cf3db0ed10531d2131aa1ed74b96259645b26b373  a7c-200-native-sound-handoff.txt
48fdecc7d410db411edb00f3b5b9e050c64b9fc798230a3d9f88460f56a1b1fc  a7c-200-catalog-init-result.txt
43f42c76ae171fc89a5478cddc23618ed7f67c9aa062ba6257a77ee7b7940129  a7c-200-catalog-recovery.txt
```
