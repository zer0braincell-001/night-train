"""lembar.py folder keluar.png kolom : gabungkan semua png di folder jadi satu lembar."""
import sys, glob
from PIL import Image
im=[Image.open(x).convert('RGB') for x in sorted(glob.glob(sys.argv[1]+'/*.png'))]; w,h=im[0].size; c=int(sys.argv[3])
s=Image.new('RGB',(w*c,h*((len(im)+c-1)//c)))
for i,q in enumerate(im): s.paste(q,(i%c*w,i//c*h))
s.save(sys.argv[2]); print(s.size)
