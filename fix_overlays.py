from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"

def create(text, filename):
    img = Image.new('RGBA', (1080, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, 42)
    lines = textwrap.wrap(text, width=35)
    current_h = 150
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        draw.text(((1080 - w) // 2, current_h), line, font=font, fill=(255, 255, 255, 255))
        current_h += 50
    img.save(filename)

create('Sana değer vermeyenleri eledikten sonra gelen o ağır ama huzurlu sessizlik :', 'u_berakleitos_premium.png')
create('(Kendi yalnızlığını sevmeyen insan, özgürlüğünü de sevemez.)', 'l_berakleitos_premium.png')
