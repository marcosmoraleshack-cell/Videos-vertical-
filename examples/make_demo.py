"""Generate two original sample images without external dependencies."""
from pathlib import Path
import math
base = Path(__file__).resolve().parent
w,h=480,600
for name, hue in [('planet',0),('orbit',1)]:
    pixels=bytearray()
    for y in range(h):
        for x in range(w):
            r=math.hypot(x-240,y-245)
            if r<130:
                light=max(0,1-r/170)*(.5+.5*(1-x/w))
                color=(int(17+light*68),int(65+light*115),int(100+light*140)) if hue==0 else (int(110+light*120),int(48+light*92),int(18+light*45))
                if math.sin(x*.07+math.sin(y*.09)*3)+math.cos(y*.06)>1: color=tuple(min(255,int(v*1.3)) for v in color)
            elif (x*7919+y*104729)%1201<4: color=(185,200,218)
            else: color=(8+y//80,13+y//60,29+y//45)
            pixels.extend(color)
    (base/(name+'.ppm')).write_bytes(f'P6\n{w} {h}\n255\n'.encode()+pixels)
