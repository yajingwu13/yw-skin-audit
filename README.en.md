# Maya Skin Audit

**Character skin weight validation toolkit** · [简体中文](README.md)

Designed for game character rigging and automated skinning workflows. Find unexpected joint influences even when weights sum to one, and review weight differences at matching vertices on modular geometry.

## Features

| Module | Function |
| --- | --- |
| Regional influences | Flag influences outside an explicit permitted-joint list |
| Influence count | Configure the maximum number of active joints per vertex |
| Normalization | Review weight sums and vertices without active weights |
| Helper joints | Include approved twist and helper joints in the region |
| Seam review | Compare per-joint weights at explicitly matched vertices |
| Reports | Identify flagged vertex IDs, rule codes and influences |

## Example

A right hand vertex has 96% palm weight and 4% left foot weight. Its total is one, so normalization alone would not flag it. The region rule identifies the unexpected influence.

| Vertex | Weight distribution | Result |
| --- | --- | --- |
| 12 | Palm 96%, left foot 4% | Outside region |
| 13 | Wrist 80%, approved helper 20% | Allowed |
| 15 | Five active influences | Above example limit of four |

Download and open the [interactive data demo](demo.html) to explore synthetic before/after examples.

## Maya workflow

Select vertices on a single skinned mesh in Python 3 Maya. Open the Python Script Editor, substitute the downloaded folder, and run:

```python
import sys
sys.path.insert(0, r"D:/tools/maya-skin-audit")
import maya_reader
print(maya_reader.list_influences())
```

Choose the permitted subset of joint paths for the selected region and call:

```python
paths = ["|root|arm_R|wrist_R", "|root|arm_R|wrist_R|palm_R"]
result = maya_reader.review("hand_R", paths, limit=4)
```

## Command-line examples

```bash
python skin_audit.py samples/before.json
python skin_audit.py samples/after.json
python seam_review.py samples/seam.json
```

Seam review compares explicitly matched vertex pairs with a configurable threshold. Differences are review prompts; inspect deformation in motion. The toolkit reads data and does not automatically edit weights.

## Project layout

- `skin_audit.py` — regional rules and JSON reports
- `maya_reader.py` — Maya Python API 2.0 reader
- `seam_review.py` — modular mesh seam comparison
- `samples/` — synthetic weights and example reports

Independent personal technical art project, developed with AI assistance and synthetic data.
