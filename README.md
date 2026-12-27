# 驯龙学院 · SoDOff 简体中文补丁

适用 **iOS 3.31.0.267449**，非官方校译版 **2.1.3**。需要自备同版原始简中语言表。补丁包含 5,344 条新增记录和 965 条已有记录的更新，合并后共 13,165 行。未逐句核对的批量机翻不在公开版内，游戏里仍会有部分英文。

- [中文增量](zh-CN.json) 按游戏文字编号索引。包含「没牙仔」等角色译名、任务提示、战斗目标和界面文字。
- [术语表](glossary.tsv) 可查询中英文名称。
- [界面映射](ui.json) 为登录页 16 处和选龙页 13 处标签补上文字编号，保留原来的英文回退。

## 生成中文表

下载本分支并解压，在仓库根目录使用 Python 3.10 或更新版本。将原始文件放在仓库外。下面的路径仅作示例，输出目录必须尚不存在。

```sh
python3 build.py ../LocaleData.zh-cn.xml ../sod-zh
```

原始文件来自同版 iOS 资源的 `Mid/data/LocaleData.zh-cn.xml`。请勿用编辑器重新保存，换行变化也会影响版本校验。基础功能仅使用标准库。

| 文件 | SHA-256 |
| --- | --- |
| 原始简中表 | `99ceecb2fcb6665490def9ed326f94fed51eea8c8476b33e4ad272d22f4273fc` |
| 输出 Data/Raw/data/LocaleData.zh-cn.xml | `098d59292a15e188337192382c2a2770a5824d768ceb6b4f72fcfff814723f0b` |

## 可选的 iOS 资源

提供同版原始 IPA 时，工具会另生成带中文条目的资源清单副本。要补界面文字，还需要 UnityPy 1.25.4 和本地备份中对应的原始资源。选龙页文件可能要在首次进入后才出现。

| 参数 | 本地输入 |
| --- | --- |
| `--ipa` | 同版原始 SoDOff.ipa |
| `--login` | Library/UnityCache/Shared/logindm/版本目录/__data |
| `--selection` | Library/UnityCache/Shared/pfuiftuedragonselection/版本目录/__data |

```sh
python3 -m venv ../sod-venv
../sod-venv/bin/python -m pip install UnityPy==1.25.4
../sod-venv/bin/python build.py ../LocaleData.zh-cn.xml ../sod-full \
  --ipa ../SoDOff.ipa --login ../login.original --selection ../selection.original
```

输出的 `Data/` 对应应用资源目录，`ui/pfuiftuedragonselection/__data` 是选龙界面副本。工具不连接设备、不签名、不覆盖原件。游戏可能优先读取本地缓存，单独替换语言表不能让无编号的界面自动显示中文。请保留备份。

## 验证范围与反馈

2.1.2 的登录菜单及选龙页已在 iPad mini 7 上验证。2.1.3 缩短了两条选龙说明，已核对字体宽度和离线构建结果，未在设备上复测换行。宣传图中的英文未处理。

反馈漏译时，请注明场景、文本编号或简短原句。请勿提交游戏安装包、原始语言表、登录资料、设备备份或未遮挡个人信息的截图。
