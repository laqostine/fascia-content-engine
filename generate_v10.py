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

def render_v10_debug(post_id, query, upper, lower, start_str, end_str):
    print(f"\n--- Generating: {post_id} ---")
    temp_v = f"temp_{post_id}.mp4"
    u_img = f"u_{post_id}.png"
    l_img = f"l_{post_id}.png"
    
    # Use a simpler download strategy first
    print(f"Downloading clip for {post_id}...")
    yt_cmd = [
        "yt-dlp", query, 
        "-f", "bestvideo[vcodec^=avc1][height<=1080]+bestaudio[acodec^=mp4a]/best[ext=mp4]",
        "--download-sections", f"*{start_str}-{end_str}", 
        "-o", temp_v, "--force-overwrites"
    ]
    
    dl_result = subprocess.run(yt_cmd, capture_output=True, text=True)
    if dl_result.returncode != 0:
        print(f"Download Error: {dl_result.stderr}")
        return None

    if not os.path.exists(temp_v):
        print(f"Error: Temporary video file {temp_v} was not created.")
        return None

    create_adaptive_text_image(upper, u_img)
    create_adaptive_text_image(lower, l_img)
    
    output = f"final_{post_id}.mp4"
    print(f"Rendering {output}...")

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-i", temp_v,
        "-loop", "1", "-t", "7", "-i", u_img,
        "-loop", "1", "-t", "7", "-i", l_img,
        "-filter_complex",
        "[0:v]crop=ih:ih,scale=1080:1080[cropped];"
        "color=c=black:s=1080x1920[bg];"
        "[bg][cropped]overlay=(W-w)/2:(H-h)/2[base];"
        "[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];"
        "[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];"
        "[base][v1]overlay=0:0[top];"
        "[top][v2]overlay=0:1500",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-c:a", "aac", "-shortest", output
    ]
    
    ff_result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
    if ff_result.returncode != 0:
        print(f"FFmpeg Error: {ff_result.stderr}")
        return None
    
    # Cleanup only on success or failed FFmpeg (keep overlays for debugging if needed)
    # for f in [temp_v, u_img, l_img]:
    #     if os.path.exists(f): os.remove(f)
    print(f"Created successfully: {output}")
    return output

if __name__ == "__main__":
    # 1. Mentoras (Using a very stable meme search)
    render_v10_debug(
        "mentoras_relatable",
        "ytsearch1:cat stare dissociating meme green screen original",
        "POV: Denemede arka sayfayı çevirince gelen 'mezuna mı kalsam' sessizliği :",
        "O kitabı kapatma. O masadan kalkma. Sadece sıradaki soruyu çöz.",
        "00:00:02", "00:00:09"
    )
    
    # 2. Berakleitos (Using a stable Blade Runner search)
    render_v10_debug(
        "berakleitos_premium",
        "ytsearch1:blade runner 2049 memur k karlar altında 7s",
        "Sana değer vermeyenleri eledikten sonra gelen o ağır ama huzurlu sessizlik :",
        "(Kendi yalnızlığını sevmeyen insan, özgürlüğünü de sevemez.)",
        "00:00:00", "00:00:07"
    )
    
    to_open = []
    if os.path.exists("final_mentoras_relatable.mp4"): to_open.append("final_mentoras_relatable.mp4")
    if os.path.exists("final_berakleitos_premium.mp4"): to_open.append("final_berakleitos_premium.mp4")
    
    if to_open:
        subprocess.run(["open"] + to_open)
