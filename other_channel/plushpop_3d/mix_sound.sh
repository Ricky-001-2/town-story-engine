#!/bin/bash
# mix.sh <style> <label>
set -e
cd /tmp/claude-0/s/148935407132/scratchpad/styles
A=/home/user/town-story-engine/assets
st=$1; lab="$2"
ffmpeg -v error -y -framerate 24 -i r_$st/f_%04d.png -i vo.wav -i /home/user/town-story-engine/bounce/clips/doors1/audio/music.wav \
 -i $A/sfx/whoosh_0.wav -i $A/sfx/whoosh_1.wav -i $A/sfx/door_open_0.wav \
 -filter_complex "[1]volume=1.0[v];[2]atrim=0:4.6,volume=0.22,afade=t=out:st=4.2:d=0.4[m];[3]adelay=1400|1400,volume=0.5[w1];[4]adelay=2900|2900,volume=0.5[w2];[5]adelay=3300|3300,volume=0.35[d];[v][m][w1][w2][d]amix=inputs=5:normalize=0,atrim=0:4.6,loudnorm=I=-14:TP=-2[a];[0]scale=1080:1920:flags=lanczos,drawtext=fontfile=$A/fonts/Montserrat-900.ttf:text='$lab':fontsize=64:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=170[vv]" \
 -map "[vv]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -t 4.6 s_$st.mp4
echo mixed $st
