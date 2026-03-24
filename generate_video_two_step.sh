#!/bin/bash

# --- CONFIG ---
FONT_PATH="/System/Library/Fonts/Supplemental/Georgia.ttf"
POST_ID="procrastination_cinematic_final"
VIDEO_SEARCH_QUERY="ytsearch1:Pedro Pascal sad edit cinematic"
START_TIME="00:00:03"
UPPER_TEXT="POV: 'Sadece 5 dakika' mola vermek için telefonu eline aldığında, aradan 2 saat geçtiğini ve hala aynı koltukta oturduğunu fark edersin :"
LOWER_TEXT="(Kendi hayatından kaçtığını sanıyorsun ama aslında kaçtığın şey sensin. - Jung)"
OUTPUT_VIDEO="final_post_${POST_ID}.mp4"
TRIMMED_CROPPED_VIDEO="intermediate_trimmed_cropped.mp4"
UPPER_IMG="u_${POST_ID}.png"
LOWER_IMG="l_${POST_ID}.png"
DURATION=7 # 7 seconds clip

# --- GENERATE TEXT IMAGES (Using a minimal Python script for reliability) ---
echo "Generating text overlay images..."
cat <<EOF > generate_text_images_bash.py
from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

FONT_PATH = "$FONT_PATH"
UPPER_TEXT = """$UPPER_TEXT"""
LOWER_TEXT = """$LOWER_TEXT"""
UPPER_IMG = "$UPPER_IMG"
LOWER_IMG = "$LOWER_IMG"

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

if __name__ == "__main__":
    create_adaptive_text_image(UPPER_TEXT, UPPER_IMG)
    create_adaptive_text_image(LOWER_TEXT, LOWER_IMG)
    print("Text images generated successfully by Python.")
EOF
python3 generate_text_images_bash.py
if [ $? -ne 0 ]; then
    echo "Error: Python script failed to generate text images."
    exit 1
fi

# --- GET DIRECT STREAM URL (Efficient) ---
echo "Getting direct video stream URL..."
STREAM_URLS=$(yt-dlp "$VIDEO_SEARCH_QUERY" -f "bestvideo[vcodec^=avc1][height<=1080]+bestaudio[acodec^=mp4a]/best" --get-url)
if [ $? -ne 0 ]; then
    echo "Error: yt-dlp failed to get stream URL."
    exit 1
fi
IFS=$'
' read -r -a URL_ARRAY <<< "$STREAM_URLS"
VIDEO_URL="${URL_ARRAY[0]}"
AUDIO_URL="${URL_ARRAY[1]}"

# --- STEP 1: TRIM AND CROP BASE VIDEO ---
echo "Step 1: Trimming and cropping base video..."
# Escaping the filter_complex string with single quotes
ffmpeg_base_cmd="ffmpeg -y -ss "${START_TIME}" -t "${DURATION}" -i "${VIDEO_URL}" -map 0:v -map 0:a? -filter_complex '[0:v]crop=ih:ih,scale=1080:1080[cropped];color=c=black:s=1080x1920[bg];[bg][cropped]overlay=(W-w)/2:(H-h)/2' -c:v libx264 -preset ultrafast -crf 23 -c:a aac -shortest "${TRIMMED_CROPPED_VIDEO}""
eval "$ffmpeg_base_cmd"
if [ $? -ne 0 ]; then
    echo "Error: FFmpeg failed in Step 1 (trim/crop)."
    exit 1
fi

# --- STEP 2: ADD OVERLAYS TO INTERMEDIATE VIDEO ---
echo "Step 2: Adding text overlays to intermediate video..."
# Escaping the filter_complex string with single quotes
ffmpeg_overlay_cmd="ffmpeg -y -i "${TRIMMED_CROPPED_VIDEO}" -loop 1 -t ${DURATION} -i "${UPPER_IMG}" -loop 1 -t ${DURATION} -i "${LOWER_IMG}" -filter_complex '[0:v][1:v]overlay=0:0[top];[top][2:v]overlay=0:1500' -c:v libx264 -preset ultrafast -crf 23 -c:a aac -shortest "${OUTPUT_VIDEO}""
eval "$ffmpeg_overlay_cmd"
if [ $? -ne 0 ]; then
    echo "Error: FFmpeg failed in Step 2 (overlays)."
    exit 1
fi

# --- CLEANUP ---
echo "Cleaning up temporary files..."
rm "${UPPER_IMG}" "${LOWER_IMG}" generate_text_images_bash.py "${TRIMMED_CROPPED_VIDEO}"

echo "Video generation complete: ${OUTPUT_VIDEO}"
open "${OUTPUT_VIDEO}"
