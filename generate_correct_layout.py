import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

# --- CONFIG ---
FONT_PATH = "/System/Library/Fonts/Supplemental/Georgia.ttf"
POST = {
    "id": "procrastination_final_layout",
    "video_url_direct": "https://www.learningcontainer.com/wp-content/uploads/2020/05/sample-mp4-file.mp4",
    "start": "00:00:00",
    "upper": "POV: 'Sadece 5 dakika' mola vermek için telefonu eline aldığında, aradan 2 saat geçtiğini ve hala aynı koltukta oturduğunu fark edersin :",
    "lower": "(Kendi hayatından kaçtığını sanıyorsun ama aslında kaçtığın şey sensin. - Jung)"
}
DURATION = 7

# --- HELPER FUNCTIONS ---
def create_adaptive_text_image(text, filename, size=(1080, 420), font_size=42):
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

def render_video_with_correct_layout(post):
    print(f"Generating text overlays...")
    upper_img_file = f"u_{post['id']}.png"
    lower_img_file = f"l_{post['id']}.png"
    create_adaptive_text_image(post['upper'], upper_img_file, size=(1080,420))
    create_adaptive_text_image(post['lower'], lower_img_file, size=(1080,420))
    
    print(f"Rendering final 9:16 layout...")
    output_video_file = f"final_layout_{post['id']}.mp4"

    # Simplified, final FFmpeg command
    ffmpeg_cmd_list = [
        "ffmpeg", "-y",
        "-ss", "0",
        "-t", str(DURATION),
        "-i", post['video_url_direct'],
        "-i", upper_img_file,
        "-i", lower_img_file,
        "-filter_complex",
        "[0:v]crop=ih:ih,scale=1080:1080[cropped];"
        "color=c=black:s=1080x1920[bg];"
        "[bg][cropped]overlay=x=0:y=(H-h)/2[base];"
        "[base][1:v]overlay=x=0:y=0[with_upper_text];"
        "[with_upper_text][2:v]overlay=x=0:y=1500",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-c:a", "copy", "-shortest",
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
    final_video = render_video_with_correct_layout(POST)
    
    if final_video and os.path.exists(final_video):
        print("Final video with correct layout is complete.")
        print("Opening video...")
        subprocess.run(f"open {final_video}", shell=True)
    else:
        print("Video generation failed. Please review the FFmpeg error output above.")
