A=("src/3/"*307825*.mp4); B=("src/3/"*313310*.mp4); C=("src/3/"*319453*.mp4)
n=0
one(){ mkdir -p clips/$1; ffmpeg -v error -y -threads 2 -ss $3 -i "$2" -t $4 -vf "fps=30,hqdn3d=2:2:4:4,scale=1920:1088:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5" -q:v 3 clips/$1/%04d.jpg; }
for x in "A 0 10" "A 15 9" "A 40 10" "A 48 11" "A 70 11" "A 100 10" "A 115 10" "A 130 11" "B 8 9" "B 20 9" "B 66 9" "B 88 9" "B 150 10" "B 190 11" "B 204 10" "B 222 9" "B 240 11" "B 252 11" "B 270 10" "C 12 9" "C 24 9" "C 54 8" "C 126 8" "C 138 9" "C 150 9"; do
set -- $x; n=$((n+1)); case $1 in A) f="${A[0]}";; B) f="${B[0]}";; C) f="${C[0]}";; esac
one $(printf %02d $n) "$f" $2 $3 & [ $((n%4)) = 0 ] && wait; done; wait
