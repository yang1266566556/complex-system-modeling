"""开发用：生成透明、抗锯齿熊猫图标。运行游戏不需要此脚本或 Pillow。

如需重绘素材，安装 Pillow 后运行：python tools/create_panda.py。
"""

from pathlib import Path
from PIL import Image, ImageDraw


def draw_panda():
    """用几何图形画一只熊猫。参数：无。返回：1024 像素 RGBA 图像。"""
    image = Image.new("RGBA", (1024, 1024))
    d = ImageDraw.Draw(image)
    dark, white, teal = "#283348", "#FFFEFA", "#3C9D97"
    # 从后往前画：影子、手脚、身体、耳朵、头、五官，避免遮挡顺序错误。
    d.ellipse((245, 875, 790, 958), fill=(38, 64, 80, 26))
    d.ellipse((255, 635, 430, 825), fill=dark)
    d.ellipse((600, 635, 775, 825), fill=dark)
    d.ellipse((315, 808, 490, 945), fill=dark)
    d.ellipse((545, 808, 720, 945), fill=dark)
    d.ellipse((335, 600, 695, 907), fill=white, outline="#D9E1E8", width=8)
    d.ellipse((155, 120, 375, 350), fill=dark)
    d.ellipse((655, 120, 875, 350), fill=dark)
    d.ellipse((207, 173, 330, 304), fill="#526071")
    d.ellipse((700, 173, 823, 304), fill="#526071")
    d.ellipse((187, 194, 843, 765), fill=white, outline="#DFE6EB", width=8)
    # 眼斑绘制在独立图层上，轻微旋转，使表情柔和。
    for center_x, angle in [(355, -18), (674, 18)]:
        patch = Image.new("RGBA", (230, 265))
        p = ImageDraw.Draw(patch)
        p.ellipse((32, 18, 198, 247), fill=dark)
        patch = patch.rotate(angle, resample=Image.Resampling.BICUBIC)
        image.alpha_composite(patch, (center_x - 115, 360))
    d = ImageDraw.Draw(image)
    for x in [374, 655]:
        d.ellipse((x - 32, 426, x + 32, 501), fill=white)
        d.ellipse((x - 14, 450, x + 21, 490), fill="#182336")
        d.ellipse((x - 9, 452, x + 2, 463), fill="white")
    for x in [291, 738]:
        d.ellipse((x - 42, 572, x + 42, 612), fill="#F2B6AE")
    d.rounded_rectangle((480, 542, 550, 582), radius=20, fill=dark)
    d.line((515, 579, 515, 605), fill=dark, width=8)
    d.arc((477, 584, 515, 624), 0, 160, fill=dark, width=7)
    d.arc((515, 584, 553, 624), 20, 180, fill=dark, width=7)
    d.rounded_rectangle((348, 742, 684, 793), radius=24, fill=teal)
    d.rounded_rectangle((575, 768, 645, 867), radius=18, fill=teal)
    d.line((590, 839, 630, 839), fill="#BFE5DA", width=10)
    return image


def main():
    """生成各缩放比例使用的 PNG，避免运行时把小图放大。参数：无。"""
    folder = Path(__file__).resolve().parents[1] / "assets"
    folder.mkdir(exist_ok=True)
    panda = draw_panda()
    # 从大图使用高质量滤波缩小，透明边缘自然过渡，不出现硬锯齿。
    for size in range(64, 257, 16):
        panda.resize((size, size), Image.Resampling.LANCZOS).save(folder / f"panda_{size}.png")


if __name__ == "__main__":
    main()
