# cad-drawing-check

本地检查 CAD 室内装饰施工图的 agent skill。离线运行，无需联网。

## 功能

1. **解析图纸** — 逐页渲染 PNG、提取尺寸标注与工艺/材料说明，生成 `report.md`
2. **质量检查清单** — 尺寸完整性、材料说明、工艺说明、跨视图一致性
3. **与 3D 模型核对** — 配合 sculta 将图纸标注与模型实测包围盒逐项对比

## 用法

```powershell
# 检查一张施工图
py scripts/check_drawing.py "图纸.pdf" --out drawing-check

# 与模型核对 (工作区装有 sculta 时)
..\..\sculta-bin\sculta.exe inspect model.glb --json
```

依赖: Python 3 + `pymupdf` (`py -m pip install pymupdf`)

## 文件

- `SKILL.md` — skill 定义与工作流程
- `scripts/check_drawing.py` — 图纸解析脚本

## License

MIT