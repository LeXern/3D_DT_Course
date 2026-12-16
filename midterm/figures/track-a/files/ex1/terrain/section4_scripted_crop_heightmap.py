# Scripted stand-in for Section 4 (TerreSculptor): crop the AHN3 DSM to the campus and export a 16-bit PNG heightmap.
# Needs: pip install tifffile imagecodecs scipy pillow numpy. Run from the exercise folder.
import tifffile, numpy as np
from scipy import ndimage
from PIL import Image
a = tifffile.imread("1 Data/AHN/R_34FN2.TIF")
c = a[500:4500, 0:2000].astype(np.float64)          # Figure 4-5: Left 0, Top 500, Width 2000, Length 4000
nod = c > 1e30                                       # NoData = 3.4028235e38
idx = ndimage.distance_transform_edt(nod, return_distances=False, return_indices=True)
f = c[tuple(idx)]                                    # fill NoData with nearest valid height
lo, hi = f.min(), f.max()
img = np.round((f - lo) / (hi - lo) * 65535).astype(np.int32)
im = Image.fromarray(img, mode='I').resize((2017, 4033), Image.BILINEAR)   # Step 13 size
Image.fromarray(np.clip(np.array(im), 0, 65535).astype(np.uint16)).save(
    "2 Terrain (TerreSculptor)/UT_campus_DSM_heightmap_2017x4033_16bit.png")
print("height range (m NAP):", lo, hi)
