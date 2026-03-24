import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

# --- CONFIG ---
FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"

def create_adaptive_text_image(text, filename, size=(1080, 420)):
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    char_count = len(text)
    base_size = 50 if char_count < 50 else (42 if char_count < 100 else 36)
    wrap_width = 30 if base_size > 45 else 40
    try:
        font = ImageFont.truetype(FONT_PATH, base_size)
    except:
        font = ImageFont.load_default()

    lines = textwrap.wrap(text, width=wrap_width)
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

def generate_single_video(post_config):
    post_id = post_config['id']
    query = post_config['video_query']
    start_time = post_config.get('start', '00:00:05')
    duration = post_config.get('duration', 7)

    temp_raw = f"raw_{post_id}.mp4"
    u_img = f"u_{post_id}.png"
    l_img = f"l_{post_id}.png"
    output = f"viral_{post_id}.mp4"
    
    print(f"1. Downloading: {query}")
    try:
        # Download with a simpler command
        yt_cmd = [
            "yt-dlp", query, 
            "-f", "mp4",
            "-o", temp_raw, "--force-overwrites", "--no-warnings",
            "--max-filesize", "50M"
        ]
        subprocess.run(yt_cmd, check=True, capture_output=True)
        
        if not os.path.exists(temp_raw):
            raise ValueError("Download failed - file not found")

        print(f"2. Rendering: {output}")
        create_adaptive_text_image(post_config['upper'], u_img)
        create_adaptive_text_image(post_config['lower'], l_img)
        
        ffmpeg_cmd = [
            "ffmpeg", "-y", 
            "-ss", start_time, "-t", str(duration), "-i", temp_raw,
            "-loop", "1", "-t", str(duration), "-i", u_img,
            "-loop", "1", "-t", str(duration), "-i", l_img,
            "-filter_complex",
            "[0:v]crop='min(iw,ih)':'min(iw,ih)',scale=1080:1080[cropped];"
            "color=c=black:s=1080x1920[bg];"
            "[bg][cropped]overlay=(W-w)/2:(H-h)/2[base];"
            "[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];"
            "[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];"
            "[base][v1]overlay=0:0[top];"
            "[top][v2]overlay=0:1500",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-c:a", "aac", "-shortest", output
        ]
        
        subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
        return output

    except Exception as e:
        print(f"Failed {post_id}: {e}")
        return None
    finally:
        for f in [temp_raw, u_img, l_img]:
            if os.path.exists(f): os.remove(f)
