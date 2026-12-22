---
name: cad-drawing-check
description: Check CAD interior decoration drawings (施工图/装饰图 PDF) locally. Parses drawing pages, extracts dimensions and material notes, and verifies a generated 3D model (sculta/GLB) against the drawing. Triggers: 检查施工图, 核对尺寸, check CAD drawing, 装饰图核对.
---

# CAD 室内装饰图本地检查

对室内装饰施工图（PDF/DWG 导出的 PDF）做本地质量检查：读取图纸、提取尺寸与工艺说明、
并可与由脚本生成的 3D 模型做尺寸核对。全程离线，不需要联网。

## 依赖

- Python 3 + `pymupdf`（PDF 解析与页面渲染）
- Strata agent 自带视觉能力读图（不依赖 Ollama/外部 VLM 服务）；
  也可派生本机子代理（strata-local 模型）做批量结构化分析
- 可选：`sculta-bin\sculta.exe`（3D 模型核对，见 verify_model 部分）

## 工作流程

### 1. 解析图纸

运行 `scripts/check_drawing.py <pdf路径>`，它会：

- 按页渲染 PNG（自动选择 DPI，保证图像不超过读取限制），保存到 `drawing-check/` 目录
- 提取每页文字层中的**数字标注**（尺寸值）与中文说明
- 输出 `drawing-check/report.md`：页清单、尺寸标注汇总、工艺/材料说明

注意：有些 CAD 导出的 PDF 文字层字体编码损坏（中文乱码）。此时以渲染页面图像为准，
用视觉读图补齐乱码部分的尺寸与说明。

### 1b. Strata + 本地模型协作（推荐）

不需要 Ollama。两种用法：

- **主代理直接查**：agent 用 `read_image` 逐页读渲染图，按下面清单核对（适合单张图纸）。
- **子代理批量查**：派生一个本机子代理（strata-local 模型），让它读 `drawing-check/`
  下的页面图和 `report.md`，按清单逐项输出结论表；主代理汇总 FAIL/WARN 项。

子代理提示词模板：给出图纸页面图片路径清单 + 检查清单（见第 2 节），
要求输出 Markdown 表格：检查项 | 图纸值 | 状态(PASS/FAIL/WARN) | 备注。

### 2. 检查清单（逐项核对并输出结论）

- **尺寸完整性**：总宽/总高/总深是否标注；分区分尺寸加起来是否等于总尺寸
- **材料说明**：板材等级（如密度板 E0/ENF）、漆种（水性烤漆）、玻璃厚度与类型（超白钢化）、
  膜类（软膜灯箱）、安装要求
- **工艺说明**：安装顺序、开槽深度、收口/密封要求、复测要求
- **一致性**：同一部件在不同视图/页面的尺寸是否互相矛盾（如前后视图标高不同）

### 3. 与 3D 模型核对（可选）

如果工作区有对应的 sculta 脚本或 GLB：

```powershell
# 从模型侧取实测包围盒
.\sculta-bin\sculta.exe inspect model.glb --json
```

把模型的 bbox 与图纸标注的总尺寸、部件尺寸逐项对比，偏差超过 1% 的标为 FAIL。

### 4. 输出报告

在 `drawing-check/report.md` 末尾追加结论表：检查项 | 图纸值 | 模型值/说明 | 状态(PASS/FAIL/WARN)。
向用户汇报时只列 FAIL 与 WARN 项。