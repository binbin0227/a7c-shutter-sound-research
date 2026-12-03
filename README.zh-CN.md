# Sony α7C 一代自定义快门音研究

[English](README.md) · **简体中文**

能否让 Sony α7C 一代（ILCE-7C，固件 2.00）在静音单张拍摄时，第一次全按快门就从机身扬声器播放一次自定义短音？我们在电脑上验证了全按识别，也在受控的同版固件回放中核对了交给模拟设备的完整样本。研究最后停在机身的声音服务上。拍摄期间，仍缺少它接收、保留并选中同一份自定义音源的证据。

**项目已封存，真机试验 0 次。** 这个公开版本提供可在电脑上直接运行的按键测试，以及同版固件的离线研究结论。仓库不提供机身安装包。原始语音、Sony 固件和 ARM 构建产物留在公开快照之外。[证据索引](evidence/README.zh-CN.md) · [研究结果和重启条件](docs/findings.md)

## 在电脑上复现按键测试

使用 Python 3.11 或更新版本，在仓库根目录运行。测试只用标准库，输入是合成按键记录，接收端把请求记在内存里。整个过程不连接相机，也不向扬声器输出。

```sh
python -B tools/test_a7c_200_full_press.py
```

预期输出最后显示 `Ran 7 tests` 和 `OK`，耗时各机不同。其中一组枚举了半按下、半按松开、全按下、全按松开组成的全部 4,096 条六事件序列。启用时若已知快门处于松开状态，且队列仍有空间，每个新的全按会产生一次请求。启用时若按键状态未知或已经按住，需要先观察到一次有效松开。[测试用例](tools/test_a7c_200_full_press.py) · [全按识别](tools/a7c_200_full_press.py)

这套早期桌面模型有容量上限，队列已满时丢弃请求。它允许松开后再次全按，且接收端忙时仍可能有一条或多条请求等待处理，数量取决于配置容量。后来首测方案另行限制为每次加载最多响一次。全按表示机主压下快门，不能单凭这条输入判断曝光完成或照片已存卡。[桌面工作线程](tools/a7c_200_desktop_player.py)

测试在内存中用整数生成 2,752 字节的短音。该样本只用于检查传递时的长度和身份。封存研究另用过 23,808 字节的 Ciallo 编码样本，这两个样本的长度、哈希和测试用途各自独立。[合成短音](tools/a7c_test_tone.py) · [样本校验](tools/a7c_200_desktop.py)

## 另外两份可审查的 C 代码

- **模式判定**只读取宿主提供的状态。桌面 C 测试覆盖 9 项，包括取值失败、模式切换和缺少提供者。宿主在真机上能否安全提供这些值是独立问题。[判定代码](native/mode.c) · [测试运行方法](native/README.zh-CN.md)
- **驻留按键观察器**保留 ARM 实现。集成构建中，已有待处理请求或正在播放时会丢弃新的全按沿。可以在电脑上交叉编译为目标文件，用合成样本校验编译结果和字节内容。此步骤不运行机身代码。[源码和编译验证方法](button/README.zh-CN.md)

## 上游参考

下表列出研究初期固定的公开源码版本。ZV-E10 是对照机型。Look Picker 的机身记录针对其自身功能。两个项目分别回答了声音资源如何被选择、第三方 UI 能否运行的问题，各自的成果仍需在目标拍摄场景里单独验证。

| 项目 | 固定提交 | 研究用途 |
|---|---|---|
| ZVE10-Plugin | [`b5ebe44`](https://github.com/nolan2628/ZVE10-Plugin/tree/b5ebe44b5b0c2fb500187f883eaa6e5e5bfea47e) | 对照 ZV-E10 的声音槽与播放请求 |
| a7c-look-picker | [`343c619`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/343c6199e038d5127783c5ccd3e2f59714fd318c) | 参考同型号 UI 的运行环境。后期模块对照另固定在 [`2939bbc`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/tree/2939bbc2ef63a421952d7633959fbd9275291af8) |
| bionz-x-research | [`4c855a4`](https://github.com/ivica00/bionz-x-research/tree/4c855a4330ab3b86da7a35988d92831e57c91373) | 参考 BIONZ X 平台的离线分析方法 |

本仓库尚未为项目原创代码指定许可证。引用的三个项目各有自己的许可条款，见对应版本的 [ZVE10-Plugin LICENSE](https://github.com/nolan2628/ZVE10-Plugin/blob/b5ebe44b5b0c2fb500187f883eaa6e5e5bfea47e/LICENSE)、[Look Picker LICENSE](https://github.com/harrisonzhenghanyu-web/a7c-look-picker/blob/2939bbc2ef63a421952d7633959fbd9275291af8/LICENSE) 和 [bionz-x-research LICENSE](https://github.com/ivica00/bionz-x-research/blob/4c855a4330ab3b86da7a35988d92831e57c91373/LICENSE)。
