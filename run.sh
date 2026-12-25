seq 0 15 | xargs -P4 -I{} python3 render.py part {} 16 && echo OK
