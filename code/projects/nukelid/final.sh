cd /home/claude/nuke/out; for i in 0 1 2 3 4 5 6 7 8; do echo "file 's$i.mp4'"; done > list.txt; D=45.44
ffmpeg -y -loglevel error -f concat -i list.txt -c copy v.mp4
ffmpeg -y -loglevel error -i v.mp4 -i voice.wav -i bed.wav -filter_complex "[1:a]aresample=44100,apad=pad_dur=5,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,asplit=2[v][k];[2:a]aresample=44100,apad=pad_dur=5,volume=1.0[b];[b][k]sidechaincompress=threshold=0.025:ratio=3:attack=12:release=260[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9:level=0[a]" -map 0:v -map "[a]" -c:v libx264 -crf 20 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t $D NukeLid_v1.mp4
ffprobe -v error -show_entries format=duration,size -of csv NukeLid_v1.mp4
