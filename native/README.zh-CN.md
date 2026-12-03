# 静音单张模式判定

[English](README.md) · **简体中文**

`mode.c` 和 `mode.h` 是原型中用于决定是否允许反馈的 C 源码。宿主提供当前模式、两个参数的读取方法，以及每次模式变更都会递增的版本号。只有拍照模式有效、两个有效值分别表示单张和静音开启、读取前后的版本号相同，函数才返回非零。驱动模式读到初始整数 0 时，默认的消息读取分支会关闭反馈。

`test_mode.c` 用进程内对象模拟宿主。它覆盖正常单张、驱动初值为零、静音关闭、读取失败、缺少消息、拍照模式未激活、未知版本、读取中切换和缺少服务这九个情形。测试仅调用模式判断函数，输出为终端文字。

在仓库根目录使用 C11 编译器。Linux 或 macOS 可以运行以下命令。

```sh
build_dir=$(mktemp -d)
cc -std=c11 -Wall -Wextra -Werror native/mode.c native/test_mode.c -o "$build_dir/mode-test" && "$build_dir/mode-test"
```

Windows PowerShell 可以使用已加入 PATH 的 Zig。

```powershell
$testExe = Join-Path ([IO.Path]::GetTempPath()) ("a7c-mode-" + [guid]::NewGuid() + ".exe")
zig cc -target x86_64-windows-gnu -std=c11 -Wall -Wextra -Werror native/mode.c native/test_mode.c -o $testExe
if ($LASTEXITCODE -eq 0) { & $testExe }
```

正常输出为 `9/9 mode checks passed`。测试覆盖默认的消息读取分支。头文件中另一个以 `A7C_LOOK_MODEL` 选择的分支依赖宿主提供已初始化且仍然有效的对象，这组测试没有覆盖它。真实宿主是否能持续提供可靠的模式版本、有效消息和对象生命周期，仍需独立证据。音频资源登记、播放和机身恢复均在本测试范围之外。
