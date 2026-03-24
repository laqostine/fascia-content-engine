import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont
# import json # No longer needed as yt-dlp is bypassed

# --- CONFIG ---
FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"
POST = {
    "id": "procrastination_cinematic_final",
    "video_url_direct": "https://www.learningcontainer.com/wp-content/uploads/2020/05/sample-mp4-file.mp4", # A generic sample video
    "start": "00:00:00", # Adjusted start time for the sample video
    "upper": "POV: 'Sadece 5 dakika' mola vermek için telefonu eline aldığında, aradan 2 saat geçtiğini ve hala aynı koltukta oturduğunu fark edersin :",
    "lower": "(Kendi hayatından kaçtığını sanıyorsun ama aslında kaçtığın şey sensin. - Jung)"
}
DURATION = 7 # 7 seconds clip

# --- HELPER FUNCTIONS ---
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
    line_heights = [draw.textbbox((0, 0), l, font=font)[3] - draw.textbbox((0, 0), l, font=font)[1] for l in lines]
    total_text_height = sum(line_heights) + (len(lines) - 1) * 15
    
    while total_text_height > 380 and base_size > 20:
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

def render_video_reliable(post):
    print(f"Generating text overlays for: {post['id']}...")
    upper_img_file = f"u_{post['id']}.png"
    lower_img_file = f"l_{post['id']}.png"
    create_adaptive_text_image(post['upper'], upper_img_file)
    create_adaptive_text_image(post['lower'], lower_img_file)
    
    print(f"Rendering final video for: {post['id']} using hardcoded URL...")
    output_video_file = f"final_post_{post['id']}_reliable.mp4"

    ffmpeg_cmd_list = [
        "ffmpeg", "-y",
        "-ss", post['start'],
        "-t", str(DURATION),
        "-i", post['video_url_direct'], # Use the hardcoded direct URL
        "-loop", "1", "-t", str(DURATION), "-i", upper_img_file,
        "-loop", "1", "-t", str(DURATION), "-i", lower_img_file,
        "-filter_complex", 
        "[0:v]crop=ih:ih,scale=1080:1080[cropped];"
        "color=c=black:s=1080x1920[bg];"
        "[bg][cropped]overlay=(W-w)/2:(H-h)/2[base];"
        "[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];"
        "[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];"
        "[base][v1]overlay=0:0[top];"
        "[top][v2]overlay=0:1500",
        "-map", "0:v",
        "-map", "0:a?", # Use 0:a? to make audio mapping optional if stream has no audio
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        "-c:a", "aac",
        "-shortest",
        output_video_file
    ]
    
    result = subprocess.run(ffmpeg_cmd_list, capture_output=True, text=True)
    if result.returncode != 0:
        print("--- FFmpeg Error ---")
        print(result.stderr)
        print("--------------------")
        return None

    os.remove(upper_img_file)
    os.remove(lower_img_file)
    print(f"Created: {output_video_file}")
    return output_video_file

if __name__ == "__main__":
    final_video = render_video_reliable(POST)
    
    if final_video and os.path.exists(final_video):
        print("Reliable video generation complete and FAST.")
        print("Opening video...")
        subprocess.run(f"open {final_video}", shell=True)
    else:
        print("Video generation failed. Please review the error output above.")
