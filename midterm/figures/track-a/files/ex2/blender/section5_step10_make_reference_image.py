"""Reference image for Section 5 Step 10: AHN3 DSM hillshade + water (AHN NoData) + 3DBAG footprints + OSM parking P3.
Georeferenced: PNG + .pgw world file, RD New. Extent written to out/ref_extent.json."""
import numpy as np, tifffile, pickle, json, os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from matplotlib.patches import Polygon as MP
from osm_reference_features import PARKING_P3
OUT="out/3 Blender"; os.makedirs(OUT,exist_ok=True)
x0,x1,y0,y1=255420,255900,473260,473620           # 480 x 360 m
PX=0.25                                            # m per output pixel
d=tifffile.imread("/mnt/user-data/uploads/2 - Making a 2D building plot in QGIS and exporting it to Blender/1 Data/AHN3_DSM_Horst_x255000-256000_y472800-473800.tif")
d[d<-1000]=np.nan
X0,Y1=255000,473800
sub=d[int((Y1-y1)/.5):int((Y1-y0)/.5), int((x0-X0)/.5):int((x1-X0)/.5)]
water=np.isnan(sub)
g=np.nanpercentile(sub,8)
dd=np.where(water,g-0.5,sub)
ls=LightSource(315,45)
hs=ls.hillshade(dd,vert_exag=2.5,dx=.5,dy=.5)
ndsm=np.clip((dd-g)/12,0,1)
rgb=np.dstack([0.86-0.45*ndsm,0.90-0.25*ndsm,0.80-0.45*ndsm])*(0.55+0.45*hs[...,None])
rgb[water]=[0.62,0.78,0.92]
W,H=int((x1-x0)/PX),int((y1-y0)/PX)
fig=plt.figure(figsize=(W/100,H/100),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.axis('off')
ax.imshow(np.clip(rgb,0,1),extent=(x0,x1,y0,y1),interpolation='bilinear')
fps=pickle.load(open('fps.pkl','rb'))
for n,(geom,h) in fps.items():
    for p in getattr(geom,'geoms',[geom]):
        bx=p.bounds
        if bx[2]<x0 or bx[0]>x1 or bx[3]<y0 or bx[1]>y1: continue
        ax.add_patch(MP(np.array(p.exterior.coords),fc=(0.85,0.72,0.66,0.85),ec=(0.55,0.35,0.3),lw=1.2))
ax.add_patch(MP(np.array(PARKING_P3),fc=(0.75,0.75,0.75,0.45),ec=(0.4,0.4,0.4),lw=1.2,ls='--'))
ax.text(255560,473425,'P3',fontsize=28,color='0.25',rotation=-12)
ax.text(255440,473600,'N ↑',fontsize=40,color='0.2')
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
fn=os.path.join(OUT,'reference_Horst_north_x255420-255900_y473260-473620.png')
fig.savefig(fn,dpi=100); plt.close(fig)
open(fn[:-4]+'.pgw','w').write(f"{PX}\n0\n0\n{-PX}\n{x0+PX/2}\n{y1-PX/2}\n")
json.dump(dict(x0=x0,x1=x1,y0=y0,y1=y1,px=PX,file=os.path.basename(fn)),open('out/ref_extent.json','w'))
from PIL import Image; print(Image.open(fn).size)
