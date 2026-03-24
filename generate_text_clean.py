from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"

def create(text, filename):
    img = Image.new('RGBA', (1080, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, 44)
    lines = textwrap.wrap(text, width=32)
    current_h = (420 - len(lines)*60)//2
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        draw.text(((1080 - w) // 2, current_h + i*60), line, font=font, fill=(255, 255, 255, 255))
    img.save(filename)

create('Sana değer vermeyenleri eledikten sonra gelen o ağır ama huzurlu sessizlik :', 'u_clean.png')
create('(Kendi yalnızlığını sevmeyen insan, özgürlüğünü de sevemez.)', 'l_clean.png')
