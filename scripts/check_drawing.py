"""CAD 室内装饰图本地检查脚本.

用法: py check_drawing.py <drawing.pdf> [--out DIR] [--dpi N]

- 渲染每页为 PNG (自动限幅, 保证单边 <= 8000px)
- 提取文字层中的数字标注(尺寸)与中文说明
- 写出 report.md
"""
import argparse
import re
import sys
from pathlib import Path

import pymupdf

MAX_SIDE = 8000  # 渲染图像单边上限(像素), 超过则降 DPI


def pick_dpi(page, requested):
    """按页面物理尺寸选择 DPI, 保证渲染结果不超过 MAX_SIDE."""
    w_pt, h_pt = page.rect.width, page.rect.height
    # PDF 1pt = 1/72 inch; px = inch * dpi
    for dpi in range(requested, 29, -10):
        if max(w_pt, h_pt) * dpi / 72.0 <= MAX_SIDE:
            return dpi
    return 30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default="drawing-check")
    ap.add_argument("--dpi", type=int, default=150)
    args = ap.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        sys.exit(f"file not found: {pdf_path}")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(pdf_path)
    lines = [f"# 图纸检查报告: {pdf_path.name}", f"页数: {len(doc)}", ""]

    all_numbers = []
    for i, page in enumerate(doc):
        dpi = pick_dpi(page, args.dpi)
        pix = page.get_pixmap(dpi=dpi)
        img = out / f"page{i + 1}.png"
        pix.save(img)

        text = page.get_text()
        # 尺寸数字标注 (纯数字行, 可能带单位后缀)
        nums = [m.group(0) for m in re.finditer(r"\b\d+(?:\.\d+)?\s*(?:mm|cm|m)?\b", text)]
        # 过滤孤立的页码类小数字影响不大, 全部保留供人工核对
        all_numbers.extend(nums)
        # 中文说明行 (含 CJK 的文本行)
        cjk = [ln.strip() for ln in text.splitlines()
               if re.search(r"[\u4e00-\u9fff]", ln) and len(ln.strip()) > 1]
        # 乱码检测: 大量替换字符或非常规符号密度
        suspicious = sum(1 for ch in text if ch in "\ufffd\u0080-\u009f")

        lines.append(f"## 第 {i + 1} 页")
        lines.append(f"- 渲染: {img.name} ({pix.width}x{pix.height}px @ {dpi}dpi)")
        lines.append(f"- 文字层数字标注 ({len(nums)} 个): {', '.join(nums[:40])}{' ...' if len(nums) > 40 else ''}")
        if cjk:
            lines.append(f"- 中文说明行 ({len(cjk)} 行):")
            for ln in cjk[:15]:
                lines.append(f"  - {ln[:80]}")
        if suspicious > len(text) * 0.02:
            lines.append("- ⚠ 文字层疑似编码损坏(乱码), 请以渲染图像为准用视觉读图核对")
        lines.append("")

    # 尺寸汇总: 出现次数最多的标注值(通常是主尺寸)
    from collections import Counter
    top = Counter(n.split()[0] for n in all_numbers).most_common(15)
    lines.append("## 高频尺寸标注 (TOP15)")
    for val, cnt in top:
        lines.append(f"- {val}: 出现 {cnt} 次")

    report = out / "report.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"report: {report}")
    print(f"images: {out}")


if __name__ == "__main__":
    main()