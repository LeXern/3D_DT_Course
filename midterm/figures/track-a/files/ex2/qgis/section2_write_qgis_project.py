"""Writes the QGIS project (Section 2 settings: CRS RD New EPSG:28992, ellipsoid Bessel 1841, OSM XYZ basemap) with the
Section 3 layers. Plain .qgs XML, relative paths."""
import uuid, json
from pyproj import CRS
from xml.sax.saxutils import escape
def srs(epsg):
    c=CRS.from_epsg(epsg)
    return f"""<spatialrefsys nativeFormat="Wkt"><wkt>{escape(c.to_wkt())}</wkt><proj4>{escape(c.to_proj4())}</proj4>
<srsid>0</srsid><srid>{epsg}</srid><authid>EPSG:{epsg}</authid><description>{escape(c.name)}</description>
<projectionacronym></projectionacronym><ellipsoidacronym></ellipsoidacronym><geographicflag>false</geographicflag></spatialrefsys>"""
def fill(rgba,outline,w=0.46,style="solid"):
    return f"""<renderer-v2 type="singleSymbol" symbollevels="0" enableorderby="0" forceraster="0" referencescale="-1"><symbols>
<symbol type="fill" name="0" alpha="1" clip_to_extent="1" force_rhr="0" frame_rate="10" is_animated="0"><layer class="SimpleFill" enabled="1" locked="0" pass="0"><Option type="Map">
<Option name="color" type="QString" value="{rgba}"/><Option name="outline_color" type="QString" value="{outline}"/><Option name="outline_style" type="QString" value="solid"/>
<Option name="outline_width" type="QString" value="{w}"/><Option name="outline_width_unit" type="QString" value="MM"/><Option name="style" type="QString" value="{style}"/><Option name="joinstyle" type="QString" value="miter"/>
</Option></layer></symbol></symbols></renderer-v2>"""
L=[]  # (id,name,type,provider,source,srs_epsg,extra,checked)
def lid(n): return n.replace(' ','_')+'_'+uuid.uuid4().hex[:8]
L.append((lid('Water'),'Water','vector','ogr','./Water.shp',28992,fill('111,168,255,200','31,95,191,255'),True))
L.append((lid('Building'),'Building','vector','ogr','./Building.shp',28992,fill('217,217,212,230','34,34,34,255',0.6),True))
L.append((lid('New_building_outline'),'New_building_outline','vector','ogr','./New_building_outline.shp',28992,fill('0,0,0,0','227,26,28,255',0.6,'no'),False))
L.append((lid('Reference'),'Reference image (AHN3 + 3DBAG)','raster','gdal','../3 Blender/reference_Horst_north_x255420-255900_y473260-473620.png',28992,'<pipe><rasterrenderer type="multibandcolor" opacity="1" alphaBand="-1" redBand="1" greenBand="2" blueBand="3" nodataColor=""/></pipe>',False))
L.append((lid('OpenStreetMap'),'OpenStreetMap','raster','wms','type=xyz&amp;url=https://tile.openstreetmap.org/%7Bz%7D/%7Bx%7D/%7By%7D.png&amp;zmax=19&amp;zmin=0',3857,'<pipe><rasterrenderer type="singlebandcolordata" band="1" opacity="1" alphaBand="-1" nodataColor=""/></pipe>',True))
L.append((lid('AHN3_DSM'),'AHN3 DSM 0.5 m (hillshade)','raster','gdal','../1 Data/AHN3_DSM_Horst_x255000-256000_y472800-473800.tif',28992,'<pipe><rasterrenderer type="hillshade" band="1" opacity="1" alphaBand="-1" zfactor="2" azimuth="315" angle="45" multidirection="0" nodataColor=""/></pipe>',False))
tree="\n".join(f'<layer-tree-layer id="{i}" name="{n}" source="{s}" providerKey="{p}" checked="{"Qt::Checked" if c else "Qt::Unchecked"}" expanded="1"><customproperties><Option/></customproperties></layer-tree-layer>' for i,n,t,p,s,e,x,c in L)
layers=""
for i,n,t,p,s,e,x,c in L:
    geom=' geometry="Polygon" wkbType="Polygon"' if t=='vector' else ''
    enc=' encoding="UTF-8"' if t=='vector' else ''
    layers+=f"""<maplayer type="{t}"{geom} hasScaleBasedVisibilityFlag="0" maxScale="0" minScale="1e+08" autoRefreshMode="Disabled" styleCategories="AllStyleCategories">
<id>{i}</id><datasource>{s}</datasource><layername>{escape(n)}</layername><srs>{srs(e)}</srs><provider{enc}>{p}</provider>{x}</maplayer>
"""
order="".join(f'<item>{i}</item>' for i,*_ in L)
qgs=f"""<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis projectname="New building plot north of the Horst complex" version="3.40.0-Bratislava" saveUser="" saveUserFull="">
<homePath path=""/>
<title>New building plot north of the Horst complex</title>
<transaction mode="Disabled"/>
<projectFlags set=""/>
<projectCrs>{srs(28992)}</projectCrs>
<layer-tree-group><customproperties><Option/></customproperties>
{tree}
<custom-order enabled="0">{order}</custom-order>
</layer-tree-group>
<mapcanvas annotationsVisible="1" name="theMapCanvas"><units>meters</units>
<extent><xmin>255440</xmin><ymin>473300</ymin><xmax>255860</xmax><ymax>473600</ymax></extent><rotation>0</rotation>
<destinationsrs>{srs(28992)}</destinationsrs><rendermaptile>0</rendermaptile></mapcanvas>
<projectlayers>
{layers}</projectlayers>
<layerorder>{"".join(f'<layer id="{i}"/>' for i,*_ in L)}</layerorder>
<properties>
<Measure><Ellipsoid type="QString">EPSG:7004</Ellipsoid></Measure>
<Measurement><DistanceUnits type="QString">meters</DistanceUnits><AreaUnits type="QString">m2</AreaUnits></Measurement>
<Paths><Absolute type="bool">false</Absolute></Paths>
<Digitizing><DefaultSnapTolerance type="double">12</DefaultSnapTolerance></Digitizing>
</properties>
<ProjectViewSettings UseProjectScales="0" rotation="0"><DefaultViewExtent xmin="255440" ymin="473300" xmax="255860" ymax="473600">{srs(28992)}</DefaultViewExtent></ProjectViewSettings>
<snapping-settings mode="2" type="1" tolerance="12" unit="1" enabled="1" intersection-snapping="0" self-snapping="0" maxScale="0" minScale="0"><individual-layer-settings/></snapping-settings>
<topologicalEditing enabled="1"/>
<ellipsoid>EPSG:7004</ellipsoid>
</qgis>
"""
open("out/2 QGIS/New_building_plot_Horst.qgs","w",encoding="utf-8").write(qgs)
import xml.dom.minidom; xml.dom.minidom.parse("out/2 QGIS/New_building_plot_Horst.qgs"); print("XML ok", len(qgs))
