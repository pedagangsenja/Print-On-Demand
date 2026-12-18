"""banding render baharu 2x3 vs poster lama: beza piksel. guna: banding.py baru.png lama.jpg"""
import sys
from PIL import Image,ImageChops
Image.MAX_IMAGE_PIXELS=None
a=Image.open(sys.argv[1]).convert('L'); b=Image.open(sys.argv[2]).convert('L').resize(a.size)
d=ImageChops.difference(a,b); h=d.histogram(); n=sum(h)
big=sum(h[40:])/n*100; mean=sum(i*c for i,c in enumerate(h))/n
print(f'min {d.getextrema()} purata {mean:.2f} piksel>40: {big:.3f}%  bbox {d.point(lambda v:255 if v>40 else 0).getbbox()}')
