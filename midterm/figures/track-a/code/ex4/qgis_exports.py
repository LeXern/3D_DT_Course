"""Run inside QGIS's own Python (python-qgis*.bat). Makes the QGIS outputs for Exercises 2, 4 and 8:
 - Ex 8: print layout of the building layer styled by one domain (legend, title, scale bar) -> PNG, and a .qgz project
 - Ex 2: opens the scripted .qgs project to check it loads, and renders its map -> PNG
 - Ex 4: layout of the buffered OSM road network -> PNG, and a .qgz project
Log: qgis_exports_log.txt next to this script."""
import sys, traceback
from pathlib import Path
from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsRasterLayer, QgsCoordinateReferenceSystem,
                       QgsPrintLayout, QgsLayoutItemMap, QgsLayoutItemLegend, QgsLayoutItemLabel, QgsLayoutItemScaleBar,
                       QgsLayoutPoint, QgsLayoutSize, QgsUnitTypes, QgsLayoutExporter, QgsGraduatedSymbolRenderer,
                       QgsClassificationQuantile, QgsStyle, QgsFillSymbol, QgsSingleSymbolRenderer, QgsMapSettings,
                       QgsMapRendererParallelJob, QgsRectangle, QgsLayoutItemPicture, QgsGradientColorRamp)
from qgis.PyQt.QtGui import QFont, QColor
from qgis.PyQt.QtCore import QSize

HERE = Path(__file__).resolve().parent
EX = HERE.parent
LOG = HERE / "qgis_exports_log.txt"
out = []
def log(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s); LOG.write_text("\n".join(out), encoding="utf-8")

qgs = QgsApplication([], False); qgs.initQgis()
log("QGIS", QgsApplication.instance().applicationVersion() if hasattr(QgsApplication.instance(), "applicationVersion") else "")
RD = QgsCoordinateReferenceSystem("EPSG:28992")

USE_BASEMAP = "--basemap" in sys.argv
def osm_layer():
    # Headless XYZ fetching hung on the first try, so the basemap is off by default
    if not USE_BASEMAP:
        return None
    return QgsRasterLayer("type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0", "OpenStreetMap", "wms")

def make_layout(project, name, layers, extent, title, legend_layers, png, subtitle=""):
    lay = QgsPrintLayout(project); lay.initializeDefaults(); lay.setName(name)
    page = lay.pageCollection().page(0); page.setPageSize("A4", page.Landscape)
    m = QgsLayoutItemMap(lay); m.setRect(0, 0, 10, 10)
    m.attemptMove(QgsLayoutPoint(8, 22, QgsUnitTypes.LayoutMillimeters))
    m.attemptResize(QgsLayoutSize(200, 180, QgsUnitTypes.LayoutMillimeters))
    m.setCrs(RD); m.setLayers(layers); m.setExtent(extent); m.setFrameEnabled(True)
    lay.addLayoutItem(m)
    t = QgsLayoutItemLabel(lay); t.setText(title); f = QFont("Arial", 18); f.setBold(True); t.setFont(f)
    t.attemptMove(QgsLayoutPoint(8, 6, QgsUnitTypes.LayoutMillimeters)); t.attemptResize(QgsLayoutSize(280, 12, QgsUnitTypes.LayoutMillimeters))
    lay.addLayoutItem(t)
    if subtitle:
        s = QgsLayoutItemLabel(lay); s.setText(subtitle); s.setFont(QFont("Arial", 9))
        s.attemptMove(QgsLayoutPoint(212, 150, QgsUnitTypes.LayoutMillimeters)); s.attemptResize(QgsLayoutSize(80, 50, QgsUnitTypes.LayoutMillimeters))
        lay.addLayoutItem(s)
    lg = QgsLayoutItemLegend(lay); lg.setLinkedMap(m); lg.setAutoUpdateModel(False)
    root = lg.model().rootGroup(); root.clear()
    for l in legend_layers: root.addLayer(l)
    lg.setTitle("Legend"); lg.attemptMove(QgsLayoutPoint(212, 22, QgsUnitTypes.LayoutMillimeters))
    lay.addLayoutItem(lg)
    sb = QgsLayoutItemScaleBar(lay); sb.setStyle("Single Box"); sb.setLinkedMap(m); sb.applyDefaultSize()
    sb.setUnits(QgsUnitTypes.DistanceMeters); sb.setNumberOfSegments(4); sb.setUnitsPerSegment(250); sb.setUnitLabel("m")
    sb.attemptMove(QgsLayoutPoint(10, 190, QgsUnitTypes.LayoutMillimeters)); lay.addLayoutItem(sb)
    project.layoutManager().addLayout(lay)
    log(name, "layout built, exporting")
    ex = QgsLayoutExporter(lay); st = QgsLayoutExporter.ImageExportSettings(); st.dpi = 150
    r = ex.exportToImage(str(png), st)
    log(name, "export ->", png, "result", r)

# ---------- Exercise 8 ----------
try:
    tw = EX / "8 - Neighbourhood DT" / "twin_twekkelerveld"
    gpkg = tw / "data" / "processed" / "twin_twekkelerveld.gpkg"
    p = QgsProject.instance(); p.clear(); p.setCrs(RD)
    bnd = QgsVectorLayer(f"{gpkg}|layername=boundary", "Twekkelerveld boundary (CBS)", "ogr")
    b = QgsVectorLayer(f"{gpkg}|layername=buildings", "Buildings: rooftop PV potential (kWh/yr)", "ogr")
    log("ex8 layers valid", bnd.isValid(), b.isValid(), "features", b.featureCount())
    ramp = QgsGradientColorRamp(QColor(255, 255, 178), QColor(189, 0, 38))
    log("ex8 ramp ok")
    rend = QgsGraduatedSymbolRenderer("pv_kwh_yr"); rend.setClassificationMethod(QgsClassificationQuantile())
    rend.updateClasses(b, 5); rend.updateColorRamp(ramp); log("ex8 classes", len(rend.ranges()))
    # (setting stroke widths on rend.ranges() copies crashed QGIS's Python on the first try)
    b.setRenderer(rend)
    bnd.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_color": "30,60,90", "outline_width": "0.8"})))
    osm = osm_layer()
    for l in (osm, bnd, b):
        if l: p.addMapLayer(l)
    log('ex8 renderer set, making layout')
    ext = bnd.extent(); ext.grow(120)
    make_layout(p, "Ex8 energy", [x for x in (bnd, b, osm) if x], ext,
                "Twekkelerveld neighbourhood twin - energy domain: rooftop PV potential per building",
                [b, bnd], tw / "outputs" / "ex8_layout_pv_potential.png",
                "PV potential = 3D BAG roof area x assumed usable fraction / 5 m2 per kWp x PVGIS yield (1007 kWh/kWp). Class: modelled. NULL = no 3D BAG roof.\nData: BAG, 3D BAG (CC BY 4.0), PVGIS (EU JRC), CBS; ")
    p.write(str(tw / "twin_twekkelerveld.qgz")); log("ex8 project saved")
except Exception:
    log("EX8 ERROR", traceback.format_exc())

# ---------- Exercise 2: check that the scripted .qgs opens ----------
try:
    qgs2 = EX / "2 - Making a 2D building plot in QGIS and exporting it to Blender" / "2 QGIS" / "New_building_plot_Horst.qgs"
    p = QgsProject.instance(); p.clear()
    ok = p.read(str(qgs2))
    lyrs = list(p.mapLayers().values())
    log("ex2 project read:", ok, "crs", p.crs().authid(), "layers:", [(l.name(), l.isValid()) for l in lyrs])
    vec = [l for l in lyrs if l.type() == 0]
    ext = QgsRectangle(255420, 473260, 255900, 473620)
    ms = QgsMapSettings(); ms.setLayers([l for l in lyrs if l.isValid()]); ms.setDestinationCrs(p.crs())
    ms.setExtent(ext); ms.setOutputSize(QSize(1600, 1200)); ms.setBackgroundColor(QColor("white"))
    job = QgsMapRendererParallelJob(ms); job.start(); job.waitForFinished()
    img = job.renderedImage(); png = qgs2.parent / "ex2_project_opened_in_qgis.png"; img.save(str(png))
    log("ex2 render ->", png)
except Exception:
    log("EX2 ERROR", traceback.format_exc())

# ---------- Exercise 4 ----------
try:
    d = EX / "4 - Creating a 3D road network from OSM data" / "2 QGIS"
    p = QgsProject.instance(); p.clear(); p.setCrs(RD)
    styles = {"roads_main": "60,60,65", "roads_local": "95,95,100", "roads_service": "140,140,145",
              "roads_cycle": "170,70,55", "roads_foot": "205,190,160", "parking": "120,150,190"}
    vl = []
    bl = QgsVectorLayer(str(d / "1_boundary" / "project_boundary.shp"), "Project boundary", "ogr")
    bl.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_color": "200,0,0", "outline_width": "0.8", "outline_style": "dash"})))
    for name, col in styles.items():
        f = d / "3_shapefiles" / f"{name}.shp"
        if f.exists():
            l = QgsVectorLayer(str(f), name.replace("_", " "), "ogr")
            l.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({"color": col, "outline_style": "no"})))
            vl.append(l)
    osm = osm_layer()
    for l in [osm, bl] + vl:
        if l: p.addMapLayer(l)
    log("ex4 layers", [(l.name(), l.featureCount()) for l in vl])
    ext = bl.extent(); ext.grow(50)
    make_layout(p, "Ex4 roads", [x for x in list(reversed(vl)) + [bl, osm] if x], ext,
                "UT campus - OSM road network buffered by road type (RD New)", list(reversed(vl)) + [bl],
                d / "ex4_qgis_layout_roads.png",
                "OSM highway lines clipped to the boundary, reprojected to EPSG:28992 and buffered with half the road width (flat caps).\n(c) OpenStreetMap contributors, ODbL")
    p.write(str(d / "UT_campus_roads.qgz")); log("ex4 project saved")
except Exception:
    log("EX4 ERROR", traceback.format_exc())
qgs.exitQgis()
log("done")
