#!/usr/bin/env python3
"""
三台道路工程仪器（SYD-2801F / BM-X5 / SYD-2806F）MP3 教学配音一键批量生成脚本
安装依赖：pip install edge-tts
使用方法：python scripts/generate_all_audio.py
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

try:
    import edge_tts
except ImportError:
    print("[错误] 未安装 edge-tts，请先运行：pip install edge-tts")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_JSON = ROOT / "scripts" / "all_audio_scripts.json"
DEFAULT_VOICE = "zh-CN-YunxiNeural"
DEFAULT_RATE = "-12%"


async def synth_one(out_path: Path, text: str, title: str, voice: str, rate: str, force: bool) -> None:
    if out_path.exists() and not force and out_path.stat().st_size > 1024:
        print(f"  [跳过] {out_path.relative_to(ROOT)} ({out_path.stat().st_size // 1024} KB)")
        return
    for attempt in range(1, 4):
        try:
            comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
            await comm.save(str(out_path))
            print(f"  [完成] {out_path.relative_to(ROOT)} ({out_path.stat().st_size / 1024:.1f} KB) - {title}")
            return
        except Exception as exc:
            print(f"  [重试 {attempt}/3] {out_path.name} 失败: {exc}")
            await asyncio.sleep(1.5)
    raise RuntimeError(f"生成 {out_path} 失败，请检查网络连接。")


async def main() -> None:
    parser = argparse.ArgumentParser(description="批量生成三台仪器的教学 MP3 配音")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help=f"Edge-TTS 音色 (默认 {DEFAULT_VOICE})")
    parser.add_argument("--rate", default=DEFAULT_RATE, help=f"语速 (默认 {DEFAULT_RATE})")
    parser.add_argument("--force", action="store_true", help="强制覆盖重新生成")
    args = parser.parse_args()

    all_data = json.loads(SCRIPTS_JSON.read_text(encoding="utf-8"))
    total_files = 0
    total_bytes = 0

    for inst_dir, items in all_data.items():
        audio_dir = ROOT / inst_dir / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n=== 正在生成 [{inst_dir}] 共 {len(items)} 条配音 ===")
        for item in items:
            out_path = audio_dir / f"{item['id']}.mp3"
            await synth_one(out_path, item["text"], item["title"], args.voice, args.rate, args.force)
            total_files += 1
            total_bytes += out_path.stat().st_size

    print(f"\n全部完成！共生成 {total_files} 个 MP3 文件，总大小 {total_bytes / 1024:.1f} KB。")


if __name__ == "__main__":
    asyncio.run(main())
