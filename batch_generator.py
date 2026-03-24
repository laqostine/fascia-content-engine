import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

# --- CONFIG ---
FONT_PATH = "/System/Library/Fonts/HelveticaNeue.ttc"
POSTS = [
    {
        "id": "tyler",
        "video": "tyler.mp4",
        "upper": "POV: Sahip olduğun her şeyin sonunda sana sahip olduğunu anladığın o ilk özgürlük saniyesi :",
        "lower": "(Kendini kaybetmek, kendini bulmanın tek yoludur. - Carl Jung)",
        "start": "00:00:02"
    },
    {
        "id": "shinji",
        "video": "shinji.mp4",
        "upper": "POV: Kalabalığın içinde 'onlar' gibi davranırken, kendi içindeki derin boşluğu fark ettiğinde :",
        "lower": "(Başkası olmak, hiç olmamaktır. - Martin Heidegger)",
        "start": "00:00:05"
    },
    {
        "id": "walter",
        "video": "walter.mp4",
        "upper": "POV: Korkuyla yaşamayı bırakıp, sadece ne yapılması gerekiyorsa onu yapmaya başladığın o an :",
        "lower": "(Zayıflık bir seçimdir; güç ise bir inşa süreci. - Friedrich Nietzsche)",
        "start": "00:00:10"
    }
]

def create_text_image(text, filename, size=(1080, 420), font_size=38, width_limit=50):
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(FONT_PATH, font_size)
    except:
        font = ImageFont.load_default()

    lines = textwrap.wrap(text, width=width_limit)
    line_heights = [draw.textbbox((0, 0), l, font=font)[3] - draw.textbbox((0, 0), l, font=font)[1] for l in lines]
    total_text_height = sum(line_heights) + (len(lines) - 1) * 12
    current_h = (size[1] - total_text_height) // 2
    
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(((size[0] - w) // 2, current_h), line, font=font, fill=(255, 255, 255, 255))
        current_h += h + 18
    img.save(filename)

def render_post(post):
    print(f"Rendering {post['id']}...")
    u_img = f"u_{post['id']}.png"
    l_img = f"l_{post['id']}.png"
    create_text_image(post['upper'], u_img, font_size=38, width_limit=55)
    create_text_image(post['lower'], l_img, font_size=36, width_limit=55)
    
    output = f"final_{post['id']}.mp4"
    cmd = (
        f'ffmpeg -y -ss {post["start"]} -t 7 -i {post["video"]} -loop 1 -t 7 -i {u_img} -loop 1 -t 7 -i {l_img} '
        f'-filter_complex "[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];'
        f'[0:v]crop=ih:ih,scale=1080:1080,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black[bg];'
        f'[bg][v1]overlay=0:0[top];[top][v2]overlay=0:1500" '
        f'-c:v libx264 -preset fast -crf 23 -c:a aac "{output}"'
    )
    subprocess.run(cmd, shell=True, capture_output=True)
    os.remove(u_img)
    os.remove(l_img)
    print(f"Finished: {output}")

if __name__ == "__main__":
    for post in POSTS:
        render_post(post)
    print("\nBatch generation complete.")
