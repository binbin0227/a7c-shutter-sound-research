# Sony α7C 一代自定义快门音研究

[English](README.md) · **简体中文** · [运行测试](#在电脑上复现按键测试) · [欢迎协作](#欢迎协作)

本项目研究 Sony α7C 一代（ILCE-7C，固件 2.00）的自定义快门音。目标是在静音单张模式下，第一次全按快门时从机身扬声器播放一段短音。桌面测试验证了按键处理。另一次同版固件回放中，模拟音频设备收到了 Ciallo 全部 23,808 字节的编码样本，SHA-256 与源样本一致。

研究暂停在拍摄期间的声音服务交接环节，目前所有结果均来自离线实验。可先读[研究结论与重启条件](docs/findings.zh-CN.md)，再按[证据索引](evidence/README.zh-CN.md)核对原始记录和哈希。

## 欢迎协作

**全按快门时，拍摄界面如何选中声音服务之前接收的同一份自定义音源？** 在 2.00 固件回放中，接收方保留了样本，但用两种方法查询出厂目录的 67 项，都没有选中它。欢迎熟悉 Sony BIONZ X、嵌入式音频或 α7C 固件的开发者一起核对这一步。

一段同版调用记录或源码出处就可能推进研究。希望它能指出谁接收请求、调用返回后谁持有文件或缓冲区，以及拍摄界面最终选中了哪个资源。备用方案是启动时读取另一份清单，这条路线还需确认服务何时能看到文件，以及插件无法启动时如何恢复原选择值。提交线索时请注明固件构建号，区分实际观察与测试程序提供的值。欢迎通过 [Issues](https://github.com/binbin0227/a7c-shutter-sound-research/issues) 分享线索，或通过 [Pull requests](https://github.com/binbin0227/a7c-shutter-sound-research/pulls) 贡献使用合成样本的离线复现代码。

## 在电脑上复现按键测试

使用 Python 3.11 或更新版本，在仓库根目录运行。测试只用标准库，输入是合成按键记录，接收端把请求记在内存里。整个过程不连接相机，也不向扬声器输出。

```sh
python -B tools/test_a7c_200_full_press.py
```

通过时，末尾显示 `Ran 7 tests` 和 `OK`。启用时若快门已松开且队列仍有空间，每个新的全按会产生一次请求。若按键状态未知或已按住，观察器会等到一次有效松开。全按只证明快门按键被压下，曝光完成和照片存卡还需独立证据。[测试用例](tools/test_a7c_200_full_press.py) · [全按识别](tools/a7c_200_full_press.py)

桌面工作线程使用有容量上限的队列。ARM 集成构建在已有待处理请求或播放进行时丢弃新的全按。后来的首测方案将播放限制为每次加载最多一次。[桌面工作线程](tools/a7c_200_desktop_player.py) · [ARM 按键观察器](button/resident.c)

## 公开验证结果

以下检查在干净检出中实际运行，环境为 Windows 11 x86-64、CPython 3.12.14、Zig 0.13.0。测试使用生成的数据，全程在电脑上完成。

| 检查 | 环境与运行方法 | 实际结果 |
|---|---|---|
| 快门按键处理 | Python 3.11 或以上，仅用标准库。运行上方命令。 | 7/7 组通过，包含由半按、全按两档按下及松开组成的全部 4,096 条六事件序列。 |
| 静音单张模式 | C11 编译器。[Windows 和 Unix 编译命令](native/README.zh-CN.md) | 9/9 项通过，模式值和版本号由桌面宿主提供。 |
| ARM 按键观察器 | Python 和 Zig **0.13.0**。[交叉编译检查](button/README.zh-CN.md) | 生成小端 ELF32 ARM 可重定位目标文件，其中恰有一份完整的 2,752 字节合成样本。 |

23,808 字节的固件回放使用了公开仓库之外的输入。该实验的原始输出可供核对。[回放记录与样本哈希](evidence/a7c-200-ciallo.txt)

## 上游参考

下表列出研究初期固定的公开源码版本。ZV-E10 是对照机型。Look Picker 的机身记录针对其自身功能。两个项目分别回答了声音资源如何被选择、第三方 UI 能否运行的问题，各自的成果仍需在目标拍摄场景里单独验证。

| 项目 | 固定提交 | 研究用途 |
|---|---|---|
| ZVE10-Plugin | [`b5ebe44`](https://github.com/nolan2628/ZVE10-Plugin/tree/b5ebe44b5b0c2fb500187f883eaa6e5e5bfea47e) | 对照 ZV-E10 的声音槽与播放请求 |
| a7c-look-picker | [`343c619`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/343c6199e038d5127783c5ccd3e2f59714fd318c) | 参考同型号 UI 的运行环境。后期模块对照另固定在 [`2939bbc`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/2939bbc2ef63a421952d7633959fbd9275291af8) |
| bionz-x-research | [`4c855a4`](https://github.com/ivica00/bionz-x-research/tree/4c855a4330ab3b86da7a35988d92831e57c91373) | 参考 BIONZ X 平台的离线分析方法 |

## 许可证

项目原创的 Python、C 源码和测试采用 BSD 2-Clause 许可证。许可说明列出了覆盖的文件，以及三个上游项目各自适用的条款。[许可证正文](LICENSE) · [代码来源与上游许可（英文）](docs/licensing.md)
