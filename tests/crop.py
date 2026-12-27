# python3 crop.py <picture> <out> x y w h [scale]: cuts out and enlarges a part of a test picture
import sys; from PIL import Image
a, o, x, y, w, h = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); k = float(sys.argv[7]) if len(sys.argv) > 7 else 1
Image.open(a).convert('RGB').crop((x, y, x + w, y + h)).resize((int(w * k), int(h * k)), Image.LANCZOS).save(o)
