import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

# --- THE CONTENT BRAIN ---
FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"
POSTS = [
    {
        "id": "procrastination",
        "video": "meme_pedro.mp4",
        "start": "00:00:01",
        "upper": "POV: 'Sadece 5 dakika' mola vermek için telefonu eline aldığında, aradan 2 saat geçtiğini ve hala aynı koltukta oturduğunu fark edersin :",
        "lower": "(Kendi hayatından kaçtığını sanıyorsun ama aslında kaçtığın şey sensin. - Jung)"
    },
    {
        "id": "hustle_lie",
        "video": "meme_homelander.mp4",
        "start": "00:00:03",
        "upper": "Deneme sonucunu gördükten sonra, aslında tüm gün 'ders çalışmadığını' sadece kitaplarla aynı odada bulunduğunu anladığın o saniye :",
        "lower": "(Kendini kandırmak, bir başkasını kandırmaktan daha kolaydır. - Nietzsche)"
    },
    {
        "id": "confusion",
        "video": "meme_kevin.mp4",
        "start": "00:00:02",
        "upper": "POV: Herkes 'bir yerden başla' diyor ama kimse o 'bir yerin' neresi olduğunu söylemiyor :",
        "lower": "(Plan olmadan eylem, kaosa atılmış bir adımdır. - Seneca)"
    }
]

# --- THE RENDERING ENGINE ---
def create_adaptive_text_image(text, filename, size=(1080, 420)):
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    char_count = len(text)
    base_size = 52 if char_count < 50 else (44 if char_count < 100 else 38)
    wrap_width = 30 if base_size > 50 else 40
    try:
        font = ImageFont.truetype(FONT_PATH, base_size)
    except:
        font = ImageFont.load_default()

    lines = textwrap.wrap(text, width=wrap_width)
    line_heights = [draw.textbbox((0, 0), l, font=font)[3] for l in lines]
    total_text_height = sum(line_heights) + (len(lines) - 1) * 15
    
    while total_text_height > 380 and base_size > 20:
        base_size -= 2
        font = ImageFont.truetype(FONT_PATH, base_size)
        line_heights = [draw.textbbox((0, 0), l, font=font)[3] for l in lines]
        total_text_height = sum(line_heights) + (len(lines) - 1) * 15

    current_h = (size[1] - total_text_height) // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(((size[0] - w) // 2 + 2, current_h + 2), line, font=font, fill=(0, 0, 0, 100))
        draw.text(((size[0] - w) // 2, current_h), line, font=font, fill=(255, 255, 255, 255))
        current_h += h + 20
    img.save(filename)

def render_meme_post(post):
    print(f"Rendering Meme: {post['id']}...")
    u_name, l_name = f"u_{post['id']}.png", f"l_{post['id']}.png"
    create_adaptive_text_image(post['upper'], u_name)
    create_adaptive_text_image(post['lower'], l_name)
    
    output = f"meme_post_{post['id']}.mp4"
    # Optimized FFmpeg command for speed
    cmd = (
        f'ffmpeg -y -ss {post["start"]} -t 7 -i {post["video"]} -loop 1 -t 7 -i {u_name} -loop 1 -t 7 -i {l_name} '
        f'-filter_complex "[0:v]colorkey=0x00FF00:0.3:0.2,scale=1080:-1[keyed];'
        f'color=s=1080:1920:c=black[bg];[bg][keyed]overlay=(W-w)/2:(H-h)/2[base];'
        f'[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];'
        f'[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];'
        f'[base][v1]overlay=0:0[top];[top][v2]overlay=0:1500" '
        f'-c:v libx264 -preset ultrafast -crf 28 -c:a aac "{output}"'
    )
    subprocess.run(cmd, shell=True, capture_output=True)
    os.remove(u_name)
    os.remove(l_name)
    print(f"Created: {output}")

if __name__ == "__main__":
    # Re-download needed files if they were cleaned up
    if not os.path.exists("meme_pedro.mp4"):
        subprocess.run('yt-dlp "ytsearch:Pedro Pascal eating sandwich green screen template" -f "bestvideo[vcodec^=avc1]+bestaudio[acodec^=mp4a]/best" --output "meme_pedro.mp4" --max-downloads 1', shell=True, capture_output=True)
    if not os.path.exists("meme_homelander.mp4"):
        subprocess.run('yt-dlp "ytsearch:Homelander staring at screen green screen template" -f "bestvideo[vcodec^=avc1]+bestaudio[acodec^=mp4a]/best" --output "meme_homelander.mp4" --max-downloads 1', shell=True, capture_output=True)
    if not os.path.exists("meme_kevin.mp4"):
        subprocess.run('yt-dlp "ytsearch:Kevin Hart looking around bewildered green screen" -f "bestvideo[vcodec^=avc1]+bestaudio[acodec^=mp4a]/best" --output "meme_kevin.mp4" --max-downloads 1', shell=True, capture_output=True)

    for post in POSTS:
        render_meme_post(post)
    
    # Clean up downloaded meme templates
    for p in POSTS:
        if os.path.exists(p['video']):
            os.remove(p['video'])
            
    print("Replication script finished. Opening videos...")
    open_cmd = "open " + " ".join([f"meme_post_{p['id']}.mp4" for p in POSTS])
    subprocess.run(open_cmd, shell=True)
