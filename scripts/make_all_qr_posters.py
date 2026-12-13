#!/usr/bin/env python3
"""
一键生成三台仪器的 300 DPI 可打印塑封二维码贴纸 PNG
安装依赖：pip install "qrcode[pil]" pillow
使用方法：python scripts/make_all_qr_posters.py "https://你的部署主域名"
"""
import sys
from pathlib import Path
from urllib.parse import urlsplit

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print('[错误] 请先安装依赖：pip install "qrcode[pil]" pillow')
    sys.exit(1)

INSTRUMENTS = [
    {
        "slug": "syd-2801f",
        "title": "SYD-2801F 针入度试验器",
        "warn": "注意：试验前务必调平水准泡，每次测试后擦净标准针！",
        "std": "仅供实训 · 正式试验请查 JTG 3410—2025 和厂家手册",
        "footer": "课件演示：25℃ · 100g 荷载 · 5.0s · 三点平行测试",
        "out": "贴纸1_SYD-2801F针入度试验器.png",
    },
    {
        "slug": "bm-x5",
        "title": "BM-X5 数显摆式摩擦系数测定仪",
        "warn": "注意：每次摆测前必须充分洒水，并核定 126mm 滑动长度！",
        "std": "仅供实训 · 数显摆式仪正式检测请查 JTG 3450—2019（T 0969）",
        "footer": "课件演示：校零、校核滑动长度、洒水及五次摆测",
        "out": "贴纸2_BM-X5摆式摩擦系数测定仪.png",
    },
    {
        "slug": "syd-2806f",
        "title": "SYD-2806F 沥青软化点试验器",
        "warn": "注意：加热前检查浴液与搅拌，勿触碰高温烧杯！",
        "std": "仅供实训 · 正式试验请查 JTG 3410—2025 和厂家手册",
        "footer": "课件演示：保温搅拌、可控升温、双球触底及结果修约",
        "out": "贴纸3_SYD-2806F沥青软化点试验器.png",
    },
]


def load_cn_font(size: int):
    for path in [
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    ]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise RuntimeError("请先安装支持中文的字体，例如 Noto Sans CJK")


def fitted(draw, label, size, max_width):
    while size >= 12:
        font = load_cn_font(size)
        if draw.textlength(label, font=font) <= max_width:
            return font
        size -= 1
    return load_cn_font(size)

def make_one(base_url: str, cfg: dict, out_dir: Path) -> None:
    url = base_url.rstrip("/") + "/" + cfg["slug"] + "/"
    W, H = 900, 1220
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 190], fill="#0F3D6E")
    draw.text((W // 2, 72), cfg["title"], fill="#FFFFFF", font=fitted(draw, cfg["title"], 44, 850), anchor="mm")
    draw.text((W // 2, 138), "微信扫码：教学视频 · 真机仿真 · 实操考核 · 操作手册", fill="#DCEBFA", font=load_cn_font(28), anchor="mm")

    draw.rounded_rectangle([48, 225, W - 48, 315], radius=16, fill="#FFF1F0", outline="#D93025", width=4)
    draw.text((W // 2, 270), cfg["warn"], fill="#C5221F", font=fitted(draw, cfg["warn"], 28, 750), anchor="mm")

    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=1, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#111827", back_color="#FFFFFF").convert("RGB")
    side = (540 // qr_img.width) * qr_img.width
    if side < 1:
        raise ValueError("网址过长，无法生成可打印二维码")
    qr_img = qr_img.resize((side, side), Image.Resampling.NEAREST)
    qx, qy = (W - 540) // 2, 355
    draw.rounded_rectangle([qx - 22, qy - 22, qx + 562, qy + 562], radius=24, fill="#FFFFFF", outline="#CBD5E1", width=4)
    img.paste(qr_img, ((W - side)//2, qy + (540 - side)//2))

    draw.text((W // 2, 965), "请使用【微信扫一扫】打开，并调大手机媒体音量", fill="#0F172A", font=load_cn_font(27), anchor="mm")
    draw.text((W // 2, 1020), cfg["std"], fill="#475569", font=load_cn_font(21), anchor="mm")
    draw.text((W // 2, 1075), cfg["footer"], fill="#475569", font=load_cn_font(22), anchor="mm")
    draw.text((W // 2, 1155), url, fill="#64748B", font=fitted(draw, url, 21, 828), anchor="mm")

    out_path = out_dir / cfg["out"]
    img.save(out_path, dpi=(300, 300))
    print(f"[完成] {out_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('用法: python scripts/make_all_qr_posters.py "https://你的部署网址"')
        sys.exit(1)
    base = urlsplit(sys.argv[1])
    if base.scheme != "https" or not base.hostname or base.hostname in {"localhost", "127.0.0.1", "::1"} or base.username or base.password or base.query or base.fragment:
        raise SystemExit("请使用无查询参数或片段的公网 HTTPS 主网址")
    out_dir = Path("qr_posters")
    out_dir.mkdir(exist_ok=True)
    for item in INSTRUMENTS:
        make_one(sys.argv[1], item, out_dir)
    print(f"\n全部 3 张 300 DPI 贴纸已生成至 {out_dir.resolve()}，可直接打印塑封贴于对应仪器旁。")
