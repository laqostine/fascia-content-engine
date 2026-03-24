import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

# --- CONFIG ---
FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"
POST = {
    "id": "procrastination_cinematic_final",
    "video_search_query": "ytsearch1:Pedro Pascal sad edit cinematic",
    "start": "00:00:03", # Start time for the 7-second clip
    "upper": "POV: 'Sadece 5 dakika' mola vermek için telefonu eline aldığında, aradan 2 saat geçtiğini ve hala aynı koltukta oturduğunu fark edersin :",
    "lower": "(Kendi hayatından kaçtığını sanıyorsun ama aslında kaçtığın şey sensin. - Jung)"
}

# --- THE RENDERING ENGINE ---
def create_adaptive_text_image(text, filename, size=(1080, 420)):
    # This function is correct.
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

def render_final_post_fast_and_local(post):
    print(f"Downloading and trimming 7-second clip for: {post['id']}...")
    trimmed_video_path = f"trimmed_{post['id']}.mp4"
    
    # Download and trim the specific 7-second segment using yt-dlp/ffmpeg
    download_trim_cmd = (
        f'yt-dlp "{post["video_search_query"]}" -f "bestvideo[vcodec^=avc1][height<=1080]+bestaudio[acodec^=mp4a]/best" '
        f'--download-sections "*{post["start"]}-+{7}" -o "{trimmed_video_path}" --force-overwrites'
    )
    download_result = subprocess.run(download_trim_cmd, shell=True, capture_output=True, text=True)
    if download_result.returncode != 0:
        print("--- Download/Trim Error ---")
        print(download_result.stderr)
        print("---------------------------")
        return None

    print(f"Rendering Final 1:1 Version: {post['id']}...")
    u_name, l_name = f"u_{post['id']}.png", f"l_{post['id']}.png"
    create_adaptive_text_image(post['upper'], u_name)
    create_adaptive_text_image(post['lower'], l_name)
    
    output = f"final_post_{post['id']}.mp4"
    cmd = (
        f'ffmpeg -y -i "{trimmed_video_path}" -loop 1 -t 7 -i {u_name} -loop 1 -t 7 -i {l_name} '
        f'-filter_complex "'
        f'[0:v]crop=ih:ih,scale=1080:1080[cropped];'
        f'color=c=black:s=1080x1920[bg];'
        f'[bg][cropped]overlay=(W-w)/2:(H-h)/2[base];'
        f'[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];'
        f'[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];'
        f'[base][v1]overlay=0:0[top];'
        f'[top][v2]overlay=0:1500'
        f'" -c:v libx264 -preset ultrafast -crf 23 -c:a aac -shortest "{output}"'
    )
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print("--- FFmpeg Error ---")
        print(result.stderr)
        print("--------------------")
        return None

    os.remove(u_name)
    os.remove(l_name)
    os.remove(trimmed_video_path) # Clean up the trimmed video
    print(f"Created: {output}")
    return output

if __name__ == "__main__":
    final_video = render_final_post_fast_and_local(POST)
    
    if final_video and os.path.exists(final_video):
        print("
Final 1:1 version complete and FAST.")
        print("Opening video...")
        subprocess.run(f"open {final_video}", shell=True)
    else:
        print("
Video generation failed. Please review the error output above.")
