#!/usr/bin/env python3
"""
jp: 极简截屏排版渲染脚本（1080x1440 · 黄金比例 × 斐波那契 × 抖音防遮挡）
支持单张/批量截屏成卡（card）以及 实拍图+截屏 双图极简拼合（pair）。
"""

import argparse
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CANVAS_W, CANVAS_H = 1080, 1440
BG_COLOR = (242, 241, 237)      # 护眼暖灰相纸 #F2F1ED
CARD_MARGIN_X = 55              # 斐波那契 55
CARD_W = CANVAS_W - CARD_MARGIN_X * 2  # 970
CARD_RADIUS = 21                # 斐波那契 21
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def parse_crop_y(crop_str):
    if not crop_str:
        return None
    parts = crop_str.split(":")
    if len(parts) != 2:
        raise ValueError(f"--crop-y 格式应为 Y1:Y2，收到: {crop_str}")
    y1, y2 = int(parts[0]), int(parts[1])
    if y1 < 0 or y2 <= y1:
        raise ValueError(f"--crop-y 数值无效: {crop_str}")
    return (y1, y2)


def get_platform_padding(platform):
    if platform == "douyin":
        return 34, 89, 144  # pad_left, pad_right (55+89=144), min_bottom
    return 34, 34, 89       # xhs / 通用对称


def sample_card_bg(im, y1):
    arr = np.array(im)
    h, w = arr.shape[:2]
    y_end = min(h, y1 + 12)
    x1, x2 = int(w * 0.35), int(w * 0.65)
    patch = arr[y1:y_end, x1:x2]
    if patch.size == 0:
        return (255, 255, 255)
    return tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0))


def auto_crop_screenshot(im):
    """对高宽比 > 1.75 的手机全屏截屏自动去除顶部状态栏与底部指示条。"""
    w, h = im.size
    if h / max(w, 1) > 1.75:
        y1 = int(h * 0.06)
        y2 = int(h * 0.965)
        return y1, y2
    return 0, h


def make_rounded_card(card_w, card_h, radius, card_bg, border_color=(230, 228, 223)):
    pad = 40
    layer = Image.new("RGBA", (card_w + pad * 2, card_h + pad * 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        [pad, pad + 10, pad + card_w, pad + card_h + 10],
        radius=radius,
        fill=(0, 0, 0, 22),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    layer = Image.alpha_composite(layer, shadow)

    card = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle(
        [pad, pad, pad + card_w, pad + card_h],
        radius=radius,
        fill=card_bg + (255,),
        outline=border_color + (255,),
        width=1,
    )
    layer = Image.alpha_composite(layer, card)
    return layer, pad


def draw_douyin_ui_overlay(img_rgb):
    """叠加半透明抖音右侧互动栏、底部文案区与 144px 防遮挡参考线（仅验收用）。"""
    base = img_rgb.convert("RGBA")
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 144px 防遮挡虚线（红）
    x_safe = CANVAS_W - 144
    y_safe = CANVAS_H - 144
    for y in range(0, CANVAS_H, 16):
        d.line([(x_safe, y), (x_safe, min(y + 8, CANVAS_H))], fill=(225, 29, 72, 190), width=2)
    for x in range(0, CANVAS_W, 16):
        d.line([(x, y_safe), (min(x + 8, CANVAS_W), y_safe)], fill=(225, 29, 72, 190), width=2)

    # 模拟右侧互动按钮
    cx = CANVAS_W - 68
    for idx, cy in enumerate([760, 880, 990, 1100, 1210]):
        r = 38 if idx == 0 else 32
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 20, 130), outline=(255, 255, 255, 180), width=2)

    # 模拟底部文案区
    d.rounded_rectangle([32, CANVAS_H - 124, CANVAS_W - 150, CANVAS_H - 20], radius=14, fill=(15, 15, 15, 135))
    return Image.alpha_composite(base, ov).convert("RGB")


def render_single_card(src_path, out_path, platform="douyin", crop_y=None, trim_right=28, ui_overlay=False):
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    if crop_y is not None:
        y1, y2 = crop_y
        if y2 > h:
            raise ValueError(f"{src_path} 高度为 {h}，超出指定的裁切下界 {y2}")
    else:
        y1, y2 = auto_crop_screenshot(im)

    right_x = max(1, w - max(0, trim_right))
    sample_bg = sample_card_bg(im, y1)
    crop = im.crop((0, y1, right_x, y2))

    pad_left, pad_right, min_bottom = get_platform_padding(platform)
    content_w = CARD_W - pad_left - pad_right
    pad_y = 21

    max_content_h = CANVAS_H - 55 - min_bottom - pad_y * 2
    scale = min(content_w / crop.width, max_content_h / crop.height)
    new_w = int(round(crop.width * scale))
    new_h = int(round(crop.height * scale))
    crop_resized = crop.resize((new_w, new_h), Image.Resampling.LANCZOS)

    card_h = new_h + pad_y * 2
    remain_y = CANVAS_H - card_h
    card_y = int(round(remain_y * 0.382))
    if CANVAS_H - (card_y + card_h) < min_bottom:
        card_y = max(34, CANVAS_H - min_bottom - card_h)

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG_COLOR + (255,))
    card_layer, pad = make_rounded_card(CARD_W, card_h, CARD_RADIUS, sample_bg)
    canvas.alpha_composite(card_layer, (CARD_MARGIN_X - pad, card_y - pad))

    offset_x = CARD_MARGIN_X + pad_left + (content_w - new_w) // 2
    canvas.paste(crop_resized, (offset_x, card_y + pad_y))

    out_rgb = canvas.convert("RGB")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    out_rgb.save(out_path, optimize=True)

    if ui_overlay:
        ov_path = os.path.splitext(out_path)[0] + "_ui_check.png"
        draw_douyin_ui_overlay(out_rgb).save(ov_path, optimize=True)

    return out_rgb, {
        "file": out_path,
        "card_y": card_y,
        "card_h": card_h,
        "right_safe": CANVAS_W - (offset_x + new_w),
        "bottom_safe": CANVAS_H - (card_y + card_h),
    }


def render_pair(photo_path, shot_path, out_path, platform="douyin", crop_y=None, trim_right=28, ui_overlay=False):
    photo = Image.open(photo_path).convert("RGB")
    shot = Image.open(shot_path).convert("RGB")

    pad_left, pad_right, min_bottom = get_platform_padding(platform)
    top_margin = 55
    gap = 34

    # 实拍图：100% 原比例无损缩放到 970 宽，严禁裁切水印
    photo_h = int(round(CARD_W * photo.height / photo.width))
    max_photo_h = 720
    if photo_h > max_photo_h:
        scale_p = max_photo_h / photo.height
        pw = int(round(photo.width * scale_p))
        photo_resized = photo.resize((pw, max_photo_h), Image.Resampling.LANCZOS)
        photo_h = max_photo_h
    else:
        photo_resized = photo.resize((CARD_W, photo_h), Image.Resampling.LANCZOS)

    # 下方截屏卡片
    sw, sh = shot.size
    if crop_y is not None:
        y1, y2 = crop_y
    else:
        y1, y2 = auto_crop_screenshot(shot)
    right_x = max(1, sw - max(0, trim_right))
    sample_bg = sample_card_bg(shot, y1)
    crop = shot.crop((0, y1, right_x, y2))

    card_h = CANVAS_H - top_margin - photo_h - gap - min_bottom
    if card_h < 220:
        raise ValueError("实拍图过高导致下方截屏空间不足，建议改用 card 单卡轮播模式。")

    pad_y = 21
    content_w = CARD_W - pad_left - pad_right
    content_h = card_h - pad_y * 2
    scale_s = min(content_w / crop.width, content_h / crop.height)
    nw = int(round(crop.width * scale_s))
    nh = int(round(crop.height * scale_s))
    shot_resized = crop.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG_COLOR + (255,))

    # 粘贴带圆角阴影的实拍图
    p_card, p_pad = make_rounded_card(photo_resized.width, photo_h, CARD_RADIUS, (255, 255, 255))
    px = (CANVAS_W - photo_resized.width) // 2
    canvas.alpha_composite(p_card, (px - p_pad, top_margin - p_pad))
    mask = Image.new("L", (photo_resized.width, photo_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, photo_resized.width, photo_h], radius=CARD_RADIUS, fill=255)
    canvas.paste(photo_resized, (px, top_margin), mask)

    # 粘贴下方截屏卡片
    card_y = top_margin + photo_h + gap
    s_card, s_pad = make_rounded_card(CARD_W, card_h, CARD_RADIUS, sample_bg)
    canvas.alpha_composite(s_card, (CARD_MARGIN_X - s_pad, card_y - s_pad))
    sx = CARD_MARGIN_X + pad_left + (content_w - nw) // 2
    sy = card_y + pad_y + (content_h - nh) // 2
    canvas.paste(shot_resized, (sx, sy))

    out_rgb = canvas.convert("RGB")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    out_rgb.save(out_path, optimize=True)

    if ui_overlay:
        ov_path = os.path.splitext(out_path)[0] + "_ui_check.png"
        draw_douyin_ui_overlay(out_rgb).save(ov_path, optimize=True)

    return out_rgb, {
        "file": out_path,
        "photo_h": photo_h,
        "card_y": card_y,
        "card_h": card_h,
        "right_safe": CANVAS_W - (sx + nw),
        "bottom_safe": CANVAS_H - (card_y + card_h),
    }


def collect_inputs(paths):
    files = []
    for p in paths:
        if not os.path.exists(p):
            raise FileNotFoundError(f"输入路径不存在: {p}")
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                full = os.path.join(p, name)
                if os.path.isfile(full) and os.path.splitext(name)[1].lower() in IMG_EXTS:
                    files.append(full)
        else:
            if os.path.splitext(p)[1].lower() not in IMG_EXTS:
                raise ValueError(f"不支持的非图片文件: {p}")
            files.append(p)
    if not files:
        raise ValueError("未找到可处理的图片文件。")
    return files


def main():
    parser = argparse.ArgumentParser(description="jp 极简截屏排版工具（1080x1440 · 黄金比例 × 斐波那契 × 抖音防遮挡）")
    sub = parser.add_subparsers(dest="mode", required=True)

    p_card = sub.add_parser("card", help="单张或批量截屏独立成卡")
    p_card.add_argument("inputs", nargs="+", help="输入图片文件或文件夹")
    p_card.add_argument("--out", required=True, help="输出目录")
    p_card.add_argument("--platform", choices=["douyin", "xhs"], default="douyin", help="目标平台（默认 douyin）")
    p_card.add_argument("--crop-y", default=None, help="手动指定纵坐标裁切区间 Y1:Y2")
    p_card.add_argument("--trim-right", type=int, default=28, help="右侧裁切像素（默认 28 去除手机滚动条）")
    p_card.add_argument("--ui-overlay", action="store_true", help="额外输出抖音 UI 防遮挡验收图")

    p_pair = sub.add_parser("pair", help="实拍图 + 截屏 双图极简拼合（保留原图水印）")
    p_pair.add_argument("--photo", required=True, help="上方实拍原图路径")
    p_pair.add_argument("--shot", required=True, help="下方截屏原图路径")
    p_pair.add_argument("--out", required=True, help="输出 PNG 文件路径")
    p_pair.add_argument("--platform", choices=["douyin", "xhs"], default="douyin", help="目标平台（默认 douyin）")
    p_pair.add_argument("--crop-y", default=None, help="下方截屏纵坐标裁切区间 Y1:Y2")
    p_pair.add_argument("--trim-right", type=int, default=28, help="截屏右侧裁切像素（默认 28）")
    p_pair.add_argument("--ui-overlay", action="store_true", help="额外输出抖音 UI 防遮挡验收图")

    args = parser.parse_args()
    try:
        crop_y = parse_crop_y(args.crop_y)
        if args.mode == "card":
            files = collect_inputs(args.inputs)
            os.makedirs(args.out, exist_ok=True)
            thumbs = []
            for f in files:
                stem = os.path.splitext(os.path.basename(f))[0]
                out_file = os.path.join(args.out, f"{stem}_jp.png")
                img, meta = render_single_card(
                    f, out_file,
                    platform=args.platform,
                    crop_y=crop_y,
                    trim_right=args.trim_right,
                    ui_overlay=args.ui_overlay,
                )
                print(f"OK | {meta['file']} | card_y={meta['card_y']} card_h={meta['card_h']} right_safe={meta['right_safe']}px bottom_safe={meta['bottom_safe']}px")
                thumbs.append(img.resize((360, 480), Image.Resampling.LANCZOS))

            if len(thumbs) > 1:
                cols = min(4, len(thumbs))
                rows = (len(thumbs) + cols - 1) // cols
                grid = Image.new("RGB", (cols * 370 + 10, rows * 490 + 10), (26, 26, 26))
                for i, t in enumerate(thumbs):
                    r, c = divmod(i, cols)
                    grid.paste(t, (10 + c * 370, 10 + r * 490))
                grid_path = os.path.join(args.out, "preview_grid.jpg")
                grid.save(grid_path, quality=90)
                print(f"GRID | {grid_path}")

        elif args.mode == "pair":
            for p in (args.photo, args.shot):
                if not os.path.exists(p):
                    raise FileNotFoundError(f"输入文件不存在: {p}")
            _, meta = render_pair(
                args.photo, args.shot, args.out,
                platform=args.platform,
                crop_y=crop_y,
                trim_right=args.trim_right,
                ui_overlay=args.ui_overlay,
            )
            print(f"OK | {meta['file']} | photo_h={meta['photo_h']} card_y={meta['card_y']} card_h={meta['card_h']} right_safe={meta['right_safe']}px bottom_safe={meta['bottom_safe']}px")

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
