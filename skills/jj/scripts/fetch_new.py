import argparse
import concurrent.futures
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

DEFAULT_WORKSPACE = os.environ.get("FM_WORKSPACE") or os.path.join(os.getcwd(), "covers")
INDEX_FILENAME = ".fm_index.json"


def normalize_text(text: str) -> str:
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]+", "", text or "").lower()


def find_douyin_cli() -> str:
    found = shutil.which("douyin-open-cli")
    if found:
        return found
    win_default = Path(os.environ.get("LOCALAPPDATA", "")) / "douyin-open-cli" / "bin" / "douyin-open-cli.exe"
    if win_default.is_file():
        return str(win_default)
    raise FileNotFoundError("未找到 douyin-open-cli，请确认已安装并加入 PATH。")


def resolve_workspace(custom_workspace: str | None) -> tuple[Path, bool]:
    if custom_workspace:
        p = Path(custom_workspace)
        p.mkdir(parents=True, exist_ok=True)
        return p, False
    default_p = Path(DEFAULT_WORKSPACE)
    if default_p.parent.exists():
        default_p.mkdir(parents=True, exist_ok=True)
        return default_p, False
    fallback = Path.cwd() / "covers"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback, True


def load_index(index_path: Path) -> dict:
    if index_path.is_file():
        try:
            data = json.loads(index_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("done_ids"), dict):
                return data
        except Exception:
            pass
    return {"done_ids": {}}


def collect_existing_stems(workspace: Path) -> list[tuple[str, str]]:
    """收集工作台已有封面图片文件名（归一化后），用于冷启动增量识别"""
    stems: list[tuple[str, str]] = []
    if not workspace.exists():
        return stems
    for p in workspace.rglob("*"):
        if not p.is_file():
            continue
        if p.parent.name in ("_raw", "raw"):
            continue
        if p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        norm = normalize_text(p.stem)
        if len(norm) >= 4:
            stems.append((norm, str(p)))
    return stems


def match_existing_file(vid: str, desc: str, existing_stems: list[tuple[str, str]]) -> str | None:
    if vid:
        for norm, path in existing_stems:
            if vid in norm:
                return path
    nd = normalize_text(desc)
    if len(nd) < 2:
        return None
    for norm, path in existing_stems:
        # 去掉常见前缀如日期、序号
        cleaned = re.sub(r"^(20\d{6}|\d{2})+", "", norm)
        cleaned = re.sub(r"(封面|3x4|预览|v\d+)+$", "", cleaned)
        if len(cleaned) < 2:
            continue
        if cleaned in nd or (len(nd) >= 2 and nd in cleaned):
            return path
        if len(cleaned) >= 4:
            common = sum(1 for ch in set(cleaned) if ch in nd)
            if common >= 5 and (common / max(len(set(cleaned)), 1)) >= 0.65:
                return path
    return None


def fetch_aweme_list(cli: str, count: int) -> list[dict]:
    cmd = [cli, "video", "list", "--count", str(count)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    raw = proc.stdout or ""
    idx = raw.find('{"ok":')
    if idx == -1:
        err = (proc.stderr or raw).strip()
        raise RuntimeError(f"douyin-open-cli 返回异常（exit={proc.returncode}）：{err[:300]}")
    payload = json.loads(raw[idx:])
    if not payload.get("ok"):
        raise RuntimeError(f"douyin-open-cli 请求失败：{payload}")
    return ((payload.get("data") or {}).get("data") or {}).get("AwemeList") or []


def download_one(item: dict, raw_dir: Path) -> dict:
    vid = item["id"]
    dest = raw_dir / f"{vid}.jpg"
    if dest.is_file() and dest.stat().st_size > 1024:
        item["raw_path"] = str(dest)
        item["cached"] = True
        return item
    last_err = None
    for url in item.get("cover_urls") or []:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                dest.write_bytes(resp.read())
            item["raw_path"] = str(dest)
            item["cached"] = False
            return item
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"下载封面原图失败（id={vid}）：{last_err}")


def main() -> int:
    t0 = time.perf_counter()
    parser = argparse.ArgumentParser(description="一键拉取抖音新增视频并并行下载封面原图")
    parser.add_argument("--workspace", default=None, help=f"封面工作台根目录（默认：{DEFAULT_WORKSPACE}）")
    parser.add_argument("--out-dir", default=None, help="本次输出子目录（默认：<workspace>\\<M>月<D>日最新视频封面）")
    parser.add_argument("--count", type=int, default=10, help="向抖音拉取的近期作品数量（默认：10）")
    parser.add_argument("--limit", type=int, default=0, help="最多返回并下载的新增条数（0 表示不限）")
    parser.add_argument("--include-all", action="store_true", help="忽略本地索引，强制返回全部拉取作品")
    parser.add_argument("--no-download", action="store_true", help="仅列出增量清单，不下载原图")
    args = parser.parse_args()

    try:
        cli = find_douyin_cli()
        workspace, used_fallback = resolve_workspace(args.workspace)
        index_path = workspace / INDEX_FILENAME
        index_data = load_index(index_path)
        done_ids: dict = index_data.get("done_ids", {})

        now = datetime.datetime.now()
        default_sub = f"{now.month}月{now.day}日最新视频封面"
        out_dir = Path(args.out_dir) if args.out_dir else (workspace / default_sub)
        raw_dir = out_dir / "_raw"

        aweme_list = fetch_aweme_list(cli, args.count)
        existing_stems = [] if args.include_all else collect_existing_stems(workspace)

        new_items: list[dict] = []
        skipped: list[dict] = []
        auto_matched: dict[str, dict] = {}

        for entry in aweme_list:
            ii = entry.get("ItemInfo") or {}
            base = ii.get("BaseInfo") or {}
            vid = str(base.get("Id") or "").strip()
            if not vid:
                continue
            ct = int(base.get("CreateTime") or 0)
            ct_str = datetime.datetime.fromtimestamp(ct).strftime("%Y-%m-%d %H:%M") if ct else ""
            desc = (base.get("Desc") or base.get("Caption") or "").strip()
            cov = (ii.get("VideoInfo") or {}).get("Cover") or {}
            urls = cov.get("UrlList") or cov.get("url_list") or []
            if not urls:
                continue

            if not args.include_all:
                if vid in done_ids:
                    skipped.append({"id": vid, "desc": desc[:40], "reason": "index"})
                    continue
                matched_path = match_existing_file(vid, desc, existing_stems)
                if matched_path:
                    skipped.append({"id": vid, "desc": desc[:40], "reason": "existing_file", "file": matched_path})
                    auto_matched[vid] = {"desc": desc, "output": matched_path, "done_at": "auto_matched"}
                    continue

            new_items.append({
                "id": vid,
                "create_time": ct_str,
                "desc": desc,
                "width": cov.get("Width"),
                "height": cov.get("Height"),
                "cover_urls": urls,
            })

        if args.limit > 0:
            new_items = new_items[: args.limit]

        if new_items and not args.no_download:
            raw_dir.mkdir(parents=True, exist_ok=True)
            with concurrent.futures.ThreadPoolExecutor(max_workers=min(6, len(new_items))) as pool:
                futures = [pool.submit(download_one, it, raw_dir) for it in new_items]
                for fut in futures:
                    fut.result()

        # 精简输出，去掉冗余长 URL 列表
        for it in new_items:
            it.pop("cover_urls", None)

        result = {
            "ok": True,
            "workspace": str(workspace),
            "used_fallback_workspace": used_fallback,
            "out_dir": str(out_dir),
            "index_path": str(index_path),
            "elapsed_sec": round(time.perf_counter() - t0, 2),
            "total_fetched": len(aweme_list),
            "skipped_count": len(skipped),
            "new_count": len(new_items),
            "new_items": new_items,
            "auto_matched_existing": auto_matched,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
