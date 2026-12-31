# Maya Skin Audit

**角色蒙皮权重质量检查工具** · [English](README.en.md)

面向游戏角色绑定与自动蒙皮流程，帮助美术师发现数值合法但骨骼影响关系异常的顶点，以及分块模型接缝处的权重差异。

## 核心功能

| 模块 | 说明 |
| --- | --- |
| 区域异常权重 | 按指定身体区域及允许骨骼名单定位异常影响 |
| 影响骨骼数量 | 自定义单顶点有效影响骨骼数量上限 |
| 归一化检查 | 检查权重总和及无有效权重的顶点 |
| 辅助骨骼 | 支持允许名单中的辅助骨及扭转骨 |
| 接缝检查 | 比较两块网格中指定对应顶点的各骨骼权重差异 |
| 检查报告 | 输出异常顶点 ID、规则名称和骨骼影响信息 |

## 示例

右手顶点权重总和为 1，其中 4% 来自左脚骨骼。普通归一化规则不会发现该问题；区域允许名单将其标记为需要检查。

| 顶点 | 权重分布 | 判断 |
| --- | --- | --- |
| 12 | 右掌 96%，左脚 4% | 区域异常 |
| 13 | 手腕 80%，允许的辅助骨 20% | 允许 |
| 15 | 五个有效影响 | 超出示例上限 4 |

可下载并打开 [交互式数据演示](demo.html)，查看自建权重样例以及调整前后对照。

## 在 Maya 中使用

在 Python 3 版 Maya 的脚本编辑器 Python 页运行下方代码。先选择一个已蒙皮网格上的顶点，将路径替换为下载目录。

```python
import sys
sys.path.insert(0, r"D:/tools/maya-skin-audit")
import maya_reader
print(maya_reader.list_influences())
```

根据输出指定选中区域的允许骨骼完整路径，再调用：

```python
paths = ["|root|arm_R|wrist_R", "|root|arm_R|wrist_R|palm_R"]
result = maya_reader.review("hand_R", paths, limit=4)
```

## 命令行样例

```bash
python skin_audit.py samples/before.json
python skin_audit.py samples/after.json
python seam_review.py samples/seam.json
```

接缝检查采用明确指定的顶点对应关系。阈值可配置，权重差异用于提示复核；实际变形需结合动作判断。工具只读，不自动修改蒙皮数据。

## 项目结构

- `skin_audit.py` — 区域检查与 JSON 报告
- `maya_reader.py` — Maya Python API 2.0 权重读取
- `seam_review.py` — 分块接缝权重比较
- `samples/` — 自建权重数据与报告

独立个人技术美术项目，使用 AI 辅助开发与自建数据。
