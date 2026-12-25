import argparse
import datetime
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1440

DEFAULT_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simsunb.ttf",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
]


def resolve_font(custom_font: str | None = None) -> str:
    if custom_font:
        if os.path.isfile(custom_font):
            return custom_font
        raise FileNotFoundError(f"指定的字体文件不存在：{custom_font}")
    for candidate in DEFAULT_FONT_CANDIDATES:
        if os.path.isfile(candidate):
            return candidate
    raise FileNotFoundError("未找到可用的宋体字体文件，请通过 --font 指定本地宋体（.ttc/.ttf/.otf）路径。")


def trim_black_bars(img: Image.Image, thresh: int = 14) -> Image.Image:
    """自动裁去截图上下纯黑边"""
    arr = np.array(img.convert("RGB"))
    row_means = arr.mean(axis=(1, 2))
    non_black = np.where(row_means > thresh)[0]
    if len(non_black) > 0:
        return img.crop((0, int(non_black[0]), img.width, int(non_black[-1]) + 1))
    return img


def center_crop_3x4(img: Image.Image) -> Image.Image:
    """居中裁切并缩放到 1080x1440 (3:4)"""
    target_ratio = W / H
    cur_ratio = img.width / img.height
    if cur_ratio > target_ratio:
        new_w = int(img.height * target_ratio)
        left = (img.width - new_w) // 2
        img = img.crop((left, 0, left + new_w, img.height))
    else:
        new_h = int(img.width / target_ratio)
        top = (img.height - new_h) // 2
        img = img.crop((0, top, img.width, top + new_h))
    return img.resize((W, H), Image.Resampling.LANCZOS)


def compute_auto_dark(img: Image.Image) -> tuple[float, float]:
    """按 Rec.709 感知亮度均值映射纯黑蒙版不透明度"""
    arr = np.array(img.convert("RGB"), dtype=np.float32)
    luma = float((0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]).mean())
    if luma < 75.0:
        dark = 0.38
    elif luma < 105.0:
        dark = 0.45
    else:
        dark = 0.56
    return dark, luma


def measure_spaced(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: int) -> int:
    total = 0
    for i, ch in enumerate(text):
        b = draw.textbbox((0, 0), ch, font=font)
        total += b[2] - b[0]
        if i < len(text) - 1:
            total += tracking
    return total


def locate_highlight_target(lines: list[str], highlight_char: str | None, highlight_index: int = 1) -> tuple[int, int] | None:
    """定位全篇文案中要高亮的唯一单字坐标 (line_idx, char_idx)"""
    if highlight_char is None:
        return None
    target = highlight_char.strip()
    if not target:
        return None
    if len(target) != 1:
        raise ValueError(f"规范要求最多高亮 1 个字，当前 --highlight 传入了 {len(target)} 个字符：「{target}」。")
    if highlight_index < 1:
        raise ValueError(f"--highlight-index 必须是 >= 1 的整数，当前值：{highlight_index}")

    seen = 0
    for li, ln in enumerate(lines):
        for ci, ch in enumerate(ln):
            if ch == target:
                seen += 1
                if seen == highlight_index:
                    return (li, ci)
    raise ValueError(f"封面文字中只找到 {seen} 次「{target}」，无法高亮第 {highlight_index} 次出现。")


def draw_spaced(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple,
    tracking: int,
    highlight_char_index: int | None = None,
    highlight_fill: tuple | None = None,
    stroke_width: int = 1,
):
    cur_x = x
    for ci, ch in enumerate(text):
        c_fill = highlight_fill if (highlight_char_index is not None and ci == highlight_char_index) else fill
        draw.text((cur_x, y), ch, font=font, fill=c_fill, stroke_width=stroke_width, stroke_fill=c_fill)
        b = draw.textbbox((0, 0), ch, font=font)
        cur_x += (b[2] - b[0]) + tracking


def render_cover(
    src_path: str,
    out_path: str,
    lines: list[str],
    highlight_char: str | None = None,
    highlight_index: int = 1,
    dark_overlay: float | str = 0.56,
    font_path: str | None = None,
) -> str:
    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"输入图片不存在：{src_path}")

    cleaned_lines = [ln.strip() for ln in lines if ln and ln.strip()]
    if not cleaned_lines:
        raise ValueError("封面文字不能为空，请至少提供一行非空文字。")

    hl_pos = locate_highlight_target(cleaned_lines, highlight_char, highlight_index)
    resolved_font = resolve_font(font_path)

    img = Image.open(src_path).convert("RGB")
    img = trim_black_bars(img)
    img = center_crop_3x4(img)

    if isinstance(dark_overlay, str) and dark_overlay.strip().lower() == "auto":
        resolved_dark, luma = compute_auto_dark(img)
        print(f"AUTO_DARK: luma={luma:.1f} -> dark={resolved_dark:.2f}")
    else:
        try:
            resolved_dark = float(dark_overlay)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"--dark 必须是 0.0～0.95 的数字或 auto，当前值：{dark_overlay}") from exc
        if not (0.0 <= resolved_dark <= 0.95):
            raise ValueError(f"纯黑蒙版不透明度 --dark 应在 0.0 到 0.95 之间，当前值：{resolved_dark}")

    img = img.convert("RGBA")

    # 均匀纯黑半透明蒙版压暗（保留原片自然色，无暗角、不发灰）
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * resolved_dark)))
    comp = Image.alpha_composite(img, overlay)

    max_len = max(len(line) for line in cleaned_lines)
    if max_len <= 4:
        font_size, tracking = 136, 18
    elif max_len == 5:
        font_size, tracking = 124, 16
    elif max_len == 6:
        font_size, tracking = 112, 14
    else:
        font_size, tracking = 102, 12

    font = ImageFont.truetype(resolved_font, font_size)
    line_gap = int(font_size * 0.42)
    tmp_draw = ImageDraw.Draw(comp)
    widths = [measure_spaced(tmp_draw, ln, font, tracking) for ln in cleaned_lines]
    total_h = font_size * len(cleaned_lines) + line_gap * (len(cleaned_lines) - 1)
    start_y = (H - total_h) // 2

    # 轻柔暗影层
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cur_y = start_y
    for ln, lw in zip(cleaned_lines, widths):
        draw_spaced(s_draw, ln, (W - lw) // 2, cur_y + 4, font, (0, 0, 0, 140), tracking, stroke_width=1)
        cur_y += font_size + line_gap
    comp = Image.alpha_composite(comp, shadow.filter(ImageFilter.GaussianBlur(radius=6)))

    # 文字主层
    txt_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t_draw = ImageDraw.Draw(txt_layer)
    cur_y = start_y
    for li, (ln, lw) in enumerate(zip(cleaned_lines, widths)):
        hl_ci = hl_pos[1] if (hl_pos is not None and hl_pos[0] == li) else None
        draw_spaced(
            t_draw,
            ln,
            (W - lw) // 2,
            cur_y,
            font,
            fill=(248, 247, 243, 255),
            tracking=tracking,
            highlight_char_index=hl_ci,
            highlight_fill=(242, 201, 76, 255),
            stroke_width=1,
        )
        cur_y += font_size + line_gap
    comp = Image.alpha_composite(comp, txt_layer)

    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    comp.convert("RGB").save(out_path, quality=95)
    return os.path.abspath(out_path)


def build_grid(image_paths: list[str], grid_output: str, cols: int = 3) -> str:
    if not image_paths:
        raise ValueError("拼图输入图片列表为空。")
    imgs = []
    for p in image_paths:
        if not os.path.isfile(p):
            raise FileNotFoundError(f"拼图输入图片不存在：{p}")
        imgs.append(Image.open(p).convert("RGB"))
    gap = 6
    cw, ch = 360, 480
    rows = (len(imgs) + cols - 1) // cols
    grid = Image.new("RGB", (cw * cols + gap * (cols - 1), ch * rows + gap * (rows - 1)), (245, 245, 245))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        grid.paste(im.resize((cw, ch), Image.Resampling.LANCZOS), (c * (cw + gap), r * (ch + gap)))
    out_dir = os.path.dirname(os.path.abspath(grid_output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    grid.save(grid_output, quality=95)
    return os.path.abspath(grid_output)


def update_index(index_path: str, entries: dict[str, dict]) -> None:
    if not index_path or not entries:
        return
    data = {"done_ids": {}}
    if os.path.isfile(index_path):
        try:
            with open(index_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict) and isinstance(loaded.get("done_ids"), dict):
                data = loaded
        except Exception:
            pass
    data["done_ids"].update(entries)
    out_dir = os.path.dirname(os.path.abspath(index_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def run_batch(batch_spec_path: str) -> dict:
    if batch_spec_path == "-":
        spec = json.load(sys.stdin)
    else:
        with open(batch_spec_path, "r", encoding="utf-8") as f:
            spec = json.load(f)

    items = spec.get("items") or []
    if not items:
        raise ValueError("批量配置 items 为空。")

    outputs: list[str] = []
    index_entries: dict[str, dict] = {}
    mark_existing = spec.get("mark_existing") or {}
    if isinstance(mark_existing, dict):
        index_entries.update(mark_existing)

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for it in items:
        out = render_cover(
            src_path=it["input"],
            out_path=it["output"],
            lines=it["lines"],
            highlight_char=it.get("highlight"),
            highlight_index=int(it.get("highlight_index", 1)),
            dark_overlay=it.get("dark", "auto"),
            font_path=it.get("font"),
        )
        print(f"OK: {out}")
        outputs.append(out)
        vid = str(it.get("id") or "").strip()
        if vid:
            index_entries[vid] = {
                "desc": it.get("desc", ""),
                "output": out,
                "done_at": now_str,
            }

    grid_out = None
    grid_target = spec.get("grid_output")
    if len(outputs) >= 2 and grid_target:
        grid_out = build_grid(outputs, grid_target)
        print(f"GRID: {grid_out}")

    index_path = spec.get("index_path")
    if index_path and index_entries:
        update_index(index_path, index_entries)
        print(f"INDEX: {os.path.abspath(index_path)} (+{len(index_entries)})")

    return {"outputs": outputs, "grid_output": grid_out, "index_path": index_path}


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 3:4 极简抖音视频封面")
    parser.add_argument("--input", "-i", help="原片截图路径")
    parser.add_argument("--output", "-o", help="输出封面路径")
    parser.add_argument("--lines", "-l", nargs="+", help="封面文字，每一行一个参数")
    parser.add_argument("--highlight", default=None, help="可选：需要暖黄高亮的单个字（严格限制 1 个字符）")
    parser.add_argument("--highlight-index", type=int, default=1, help="可选：高亮该字在全篇文案中第几次出现（默认 1）")
    parser.add_argument("--dark", default="0.56", help="纯黑蒙版不透明度（0.0-0.95 或 auto，默认 0.56）")
    parser.add_argument("--font", default=None, help="可选：自定义宋体字体路径")
    parser.add_argument("--grid-inputs", nargs="+", help="可选：拼成 3 列主页预览图的封面列表")
    parser.add_argument("--grid-output", help="可选：主页预览图输出路径")
    parser.add_argument("--batch", help="可选：批量渲染 JSON 配置文件路径（传 - 从 stdin 读取），同进程渲染并更新索引")
    args = parser.parse_args()

    try:
        if args.batch:
            run_batch(args.batch)
            return 0
        if args.grid_inputs and args.grid_output:
            out = build_grid(args.grid_inputs, args.grid_output)
            print(f"OK: {out}")
            return 0
        if not args.input or not args.output or not args.lines:
            parser.error("单张渲染必须提供 --input、--output 和 --lines。")
        out = render_cover(
            src_path=args.input,
            out_path=args.output,
            lines=args.lines,
            highlight_char=args.highlight,
            highlight_index=args.highlight_index,
            dark_overlay=args.dark,
            font_path=args.font,
        )
        print(f"OK: {out}")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
