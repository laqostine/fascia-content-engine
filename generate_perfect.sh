#!/bin/bash

# 1. Metin görsellerini üret
python3 generate_text_clean.py

# 2. Ham ve temiz scenepack indir (MP4 formatına zorlayarak)
yt-dlp "ytsearch1:Ryan Gosling Drive scenepack no text logless 4k" -f "bestvideo[vcodec^=avc1][height<=1080]+bestaudio[acodec^=mp4a]/best[ext=mp4]/best" -o "drive_clean.mp4" --force-overwrites

# 3. FFmpeg ile 1:1 merkezleme ve 9:16 yerleşim
ffmpeg -y -ss 00:00:10 -t 7 -i drive_clean.mp4 -loop 1 -t 7 -i u_clean.png -loop 1 -t 7 -i l_clean.png \
-filter_complex "[0:v]crop='min(iw,ih)':'min(iw,ih)',scale=1080:1080[cropped];color=c=black:s=1080x1920[bg];[bg][cropped]overlay=(W-w)/2:(H-h)/2[base];[1:v]format=rgba,fade=in:st=0.5:d=1:alpha=1[v1];[2:v]format=rgba,fade=in:st=1.5:d=1:alpha=1[v2];[base][v1]overlay=0:0[top];[top][v2]overlay=0:1500" \
-c:v libx264 -preset ultrafast -crf 23 -c:a aac -shortest final_clean_drive.mp4

# 4. Aç
open final_clean_drive.mp4
