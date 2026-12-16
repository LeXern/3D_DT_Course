"""Section 3 (QGIS) reproduced in Python: new building polygon, Buffer (-14 m, flat cap, miter join),
Difference, connector to the Horst pond, export to ESRI Shapefile (EPSG:28992 RD New)."""
import math, os, shapefile, json
from shapely.geometry import Polygon, LineString, box
from shapely import affinity
from shapely.ops import split
from pyproj import CRS
from osm_reference_features import POND_HORST
OUT = "out/2 QGIS"; os.makedirs(OUT, exist_ok=True)
CX, CY, ANG, THICK = 255645.0, 473472.0, -12.0, 14.0
def world(pts): return [tuple(round(c,3) for c in affinity.translate(affinity.rotate(Polygon(pts),ANG,origin=(0,0)),CX,CY).exterior.coords[i]) for i in range(len(pts))]
def W(x,y):
    a=math.radians(ANG); return (round(CX+x*math.cos(a)-y*math.sin(a),3), round(CY+x*math.sin(a)+y*math.cos(a),3))
# Step 4: polygon drawn with Add Polygon (6 vertices)
outer_local=[(-52,-30),(52,-30),(68,0),(52,30),(-52,30),(-68,0)]
outer=Polygon([W(*p) for p in outer_local])
# Step 5: Buffer -14 m, End cap Flat, Join Miter
inner=outer.buffer(-THICK, join_style='mitre', cap_style='flat')
inner=Polygon([tuple(round(c,3) for c in p) for p in inner.exterior.coords])
# Step 6: Difference (outer minus buffered) -> building ring
building=outer.difference(inner)
# Step 7: connector polygon from the courtyard to the pond south of parking P3 (8 m wide)
ylo=-(30-THICK)   # courtyard south edge in local coords
a,b=W(6,ylo),W(14,ylo)
strip=Polygon([a,b,W(14,-200),W(6,-200)])
pond=Polygon(POND_HORST)
rest=strip.difference(pond)
conn=[g for g in getattr(rest,'geoms',[rest]) if g.distance(Polygon([a,b,W(14,ylo-1),W(6,ylo-1)]))<1e-6][0]
conn=Polygon([tuple(round(c,3) for c in p) for p in conn.exterior.coords])
# snap: put the connector's two top corners into the courtyard ring (QGIS snapping + topological editing)
ring=list(inner.exterior.coords)[:-1]
best=None
for i in range(len(ring)):
    s=LineString([ring[i],ring[(i+1)%len(ring)]])
    if s.distance(LineString([a,b]).centroid)<0.01: best=i
p0,p1=ring[best],ring[(best+1)%len(ring)]
ins=sorted([a,b],key=lambda q:(q[0]-p0[0])**2+(q[1]-p0[1])**2)
ring=ring[:best+1]+ins+ring[best+1:]
courtyard=Polygon(ring)
# replace connector corner coords by the exact same tuples
cc=[a if math.dist(p,a)<1e-3 else b if math.dist(p,b)<1e-3 else p for p in list(conn.exterior.coords)[:-1]]
conn=Polygon(cc)
assert courtyard.is_valid and conn.is_valid and building.is_valid
prj=CRS.from_epsg(28992).to_wkt(version='WKT1_ESRI')
def cw(c): return c if not Polygon(c).exterior.is_ccw else c[::-1]          # shapefile outer = clockwise
def ccw(c): return c if Polygon(c).exterior.is_ccw else c[::-1]            # shapefile hole = counter-clockwise
def write(name, feats):
    w=shapefile.Writer(os.path.join(OUT,name), shapeType=shapefile.POLYGON)
    w.field('id','N',10); w.field('name','C',40); w.field('area_m2','N',12,1)
    for i,(nm,rings) in enumerate(feats,1):
        w.poly(rings); w.record(i,nm,round(Polygon(rings[0],rings[1:]).area,1))
    w.close(); open(os.path.join(OUT,name+'.prj'),'w').write(prj); open(os.path.join(OUT,name+'.cpg'),'w').write('UTF-8')
write('New_building_outline',[('new building (drawn)',[cw(list(outer.exterior.coords))])])
write('Building',[('building ring (Difference)',[cw(list(building.exterior.coords)), ccw(list(building.interiors[0].coords))])])
write('Water',[('courtyard water (Buffered)',[cw(list(courtyard.exterior.coords))]),('connector to Horst pond',[cw(list(conn.exterior.coords))])])
info=dict(centre=[CX,CY],rotation_deg=ANG,buffer_m=-THICK,outer_area=outer.area,building_area=building.area,courtyard_area=courtyard.area,
          connector_area=conn.area,connector_len=round(conn.length/2,1),outer_bounds=outer.bounds,
          outer_vertices=len(outer.exterior.coords)-1,inner_vertices=len(inner.exterior.coords)-1,courtyard_vertices=len(ring),conn_vertices=len(cc))
json.dump(info,open('out/shp_info.json','w'),indent=1); print(json.dumps(info,indent=1))
