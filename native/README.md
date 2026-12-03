# Detecting silent single-shot mode

**English** · [简体中文](README.zh-CN.md)

`mode.c` and `mode.h` implement the prototype's decision to allow shutter feedback. The host supplies the current capture mode, access to the drive-mode and silent-shutter parameters, and a revision counter that advances whenever the mode changes. The check returns a nonzero value only if still capture is active, both parameter reads succeed and indicate single-shot drive with the silent shutter enabled, and the revision stays the same across both reads. An initial drive-mode value of zero keeps feedback disabled in the default message-based implementation.

`test_mode.c` supplies an in-process host for nine cases, including valid silent single-shot mode, an initial drive-mode value of zero, silent shutter off, a failed read, a missing message, still capture inactive, an unknown revision, a mode change during the read, and an unavailable service. The test calls the mode check and prints the result to the terminal.

Run from the repository root using a C11 compiler. On Linux or macOS, run the following commands.

```sh
build_dir=$(mktemp -d)
cc -std=c11 -Wall -Wextra -Werror native/mode.c native/test_mode.c -o "$build_dir/mode-test" && "$build_dir/mode-test"
```

On Windows, use PowerShell with Zig on your PATH.

```powershell
$testExe = Join-Path ([IO.Path]::GetTempPath()) ("a7c-mode-" + [guid]::NewGuid() + ".exe")
zig cc -target x86_64-windows-gnu -std=c11 -Wall -Wextra -Werror native/mode.c native/test_mode.c -o $testExe
if ($LASTEXITCODE -eq 0) { & $testExe }
```

The expected output is `9/9 mode checks passed`. The nine checks exercise the default message-based implementation. The alternative selected by `A7C_LOOK_MODEL` requires a host-provided object that has been initialized and remains valid. Its behavior falls outside these tests. The actual host's revision counter, message validity, and object lifetime still need independent verification. Audio registration, playback, and camera recovery are separate from this mode check.
