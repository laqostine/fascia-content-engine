import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

# --- CONFIG ---
FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"

POSTS = [
    {
        "id": "rage",
        "video": "rage_vibe.mp4",
        "start": "00:00:01",
        "upper": "POV: Instagram'daki sahte hayatlara bakıp kendi gerçeğinden nefret ettiğinde, aslında bir 'Persona' hapishanesinde olduğunu fark ediyorsun :",
        "lower": "(Başkalarının alkışına ihtiyaç duyduğun an, onların kölesi olursun. - Nietzsche)"
    },
    {
        "id": "melancholy",
        "video": "melancholy_vibe.mp4",
        "start": "00:00:05",
        "upper": "POV: Binlerce 'takipçin' varken, gecenin bir yarısı içindeki o derin ve sessiz boşluğu hiçbirinin dolduramadığını gördüğünde :",
        "lower": "(Kalabalıklar seni sadece kendinden uzaklaştırır. - Heidegger)"
    },
    {
        "id": "cerebral",
        "video": "cerebral_vibe.mp4",
        "start": "00:00:02",
        "upper": "POV: Yapay zekanın dünyayı değiştirdiği bu çağda, senin hala sadece 'tüketici' olarak kalmanın yarattığı o varoluşsal dehşet :",
        "lower": "(Zihin bir kale değilse, fırtınada ilk o yıkılır. - Stoacılık)"
    }
]

def create_adaptive_text_image(text, filename, size=(1080, 420)):
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    char_count = len(text)
    base_size = 54 if char_count < 50 else (46 if char_count < 100 else 38)
    wrap_width = 30 if base_size > 50 else 38
    try:
        font = ImageFont.truetype(FONT_PATH, base_size)
    except:
        font = ImageFont.load_default()

    lines = textwrap.wrap(text, width=wrap_width)
    line_heights = [draw.textbbox((0, 0), l, font=font)[3] - draw.textbbox((0, 0), l, font=font)[1] for l in lines]
    total_text_height = sum(line_heights) + (len(lines) - 1) * 15
    
    while total_text_height > 360 and base_size > 20:
        base_size -= 2
        font = ImageFont.truetype(FONT_PATH, base_size)
        line_heights = [draw.textbbox((0, 0), l, font=font)[3] - draw.textbbox((0, 0), l, font=font)[1] for l in lines]
        total_text_height = sum(line_heights) + (len(lines) - 1) * 15

    current_h = (size[1] - total_text_height) // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(((size[0] - w) // 2 + 2, current_h + 2), line, font=font, fill=(0, 0, 0, 100))
        draw.text(((size[0] - w) // 2, current_h), line, font=font, fill=(255, 255, 255, 255))
        current_h += h + 20
    img.save(filename)

def render_vibe_batch():
    for post in POSTS:
        print(f"Rendering {post['id']}...")
        u_name, l_name = f"u_{post['id']}.png", f"l_{post['id']}.png"
        create_adaptive_text_image(post['upper'], u_name)
        create_adaptive_text_image(post['lower'], l_name)
        
        output = f"vibe_{post['id']}.mp4"
        cmd = (
            f'ffmpeg -y -ss {post["start"]} -t 7 -i {post["video"]} -loop 1 -t 7 -i {u_name} -loop 1 -t 7 -i {l_name} '
            f'-filter_complex "[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];'
            f'[0:v]crop=ih:ih,scale=1080:1080,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black[bg];'
            f'[bg][v1]overlay=0:0[top];[top][v2]overlay=0:1500" '
            f'-c:v libx264 -preset fast -crf 23 -c:a aac "{output}"'
        )
        subprocess.run(cmd, shell=True, capture_output=True)
        os.remove(u_name)
        os.remove(l_name)
        print(f"Created: {output}")

if __name__ == "__main__":
    render_vibe_batch()
