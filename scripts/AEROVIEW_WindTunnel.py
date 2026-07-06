# PROJECT AEROVIEW - Wind Tunnel FreeCAD Script
import FreeCAD as App
import FreeCADGui as Gui
import Part
import math
# Close existing document if open
doc_name = "AEROVIEW_WindTunnel"
if doc_name in App.listDocuments():
    App.closeDocument(doc_name)
doc = App.newDocument(doc_name)
doc.Label = "AEROVIEW"
# ── Global Parameters (all mm) ──────────────────────────
WALL_T   = 5.0
FRAME_W  = 20.0
ACRYLIC_T = 3.0
TS_EXT   = 240.0
TS_INT   = 232.0
TS_LEN   = 400.0
CON_LEN  = 280.0
CON_IN   = 360.0
CON_OUT  = TS_INT
HC_SIZE  = TS_INT
HC_DEPTH = 50.0
HC_TUBE_ID = 8.0
HC_TUBE_OD = 9.0
NOZZLE_BOX_LEN = 20.0
NOZZLE_GAP     = 25.0
NOZZLE_SLIT_W  = 1.0
NOZZLE_SLIT_H  = 7.5
NOZZLE_BOX_H   = 30.0
DIF_LEN  = 300.0
DIF_OUT  = 260.0
FB_SIZE  = 260.0
FB_LEN   = 150.0
FAN_SIZE = 120.0
FAN_T    = 25.0
# ── Z Positions ─────────────────────────────────────────
z_con   = 0.0
z_hc    = z_con + CON_LEN
z_gap   = z_hc + HC_DEPTH
z_noz   = z_gap + NOZZLE_GAP
z_ts    = z_noz + NOZZLE_BOX_LEN
z_dif   = z_ts + TS_LEN
z_fan   = z_dif + DIF_LEN
z_positions = {
    "contraction_start": z_con,
    "honeycomb_start":   z_hc,
    "nozzle_start":      z_noz,
    "testsection_start": z_ts,
    "diffuser_start":    z_dif,
    "fanbox_start":      z_fan,
}
# ── Colors ───────────────────────────────────────────────
COL_WOOD    = (0.76, 0.60, 0.42)
COL_GRAY    = (0.75, 0.75, 0.75)
COL_BLUE    = (0.40, 0.40, 0.60)
COL_ACRYLIC = (0.70, 0.90, 1.00)
COL_DARK    = (0.15, 0.15, 0.15)
COL_FAN     = (0.50, 0.50, 0.50)
COL_SMOKE   = (0.20, 0.50, 0.80)
COL_GREEN   = (0.10, 0.70, 0.10)
# ── Utility ──────────────────────────────────────────────
def add_shape(name, shape, color, transparency=0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.ViewObject.ShapeColor = color
    obj.ViewObject.Transparency = transparency
    return obj
def ring_frame(name, outer_w, inner_w, thickness, z_start, color):
    outer = Part.makeBox(outer_w, outer_w, thickness,
                         App.Vector(-outer_w/2, -outer_w/2, z_start))
    inner = Part.makeBox(inner_w, inner_w, thickness + 2,
                         App.Vector(-inner_w/2, -inner_w/2, z_start - 1))
    return add_shape(name, outer.cut(inner), color)
# ── Module 1: Contraction ────────────────────────────────
def make_contraction():
    z0 = z_con
    z1 = z0 + CON_LEN
    hi = CON_IN  / 2.0
    ho = CON_OUT / 2.0
    panels = [
        ("CON_Top",   [(-hi,  hi, z0), ( hi,  hi, z0), ( ho,  ho, z1), (-ho,  ho, z1)]),
        ("CON_Bot",   [(-hi, -hi, z0), (-ho, -ho, z1), ( ho, -ho, z1), ( hi, -hi, z0)]),
        ("CON_Left",  [(-hi, -hi, z0), (-hi,  hi, z0), (-ho,  ho, z1), (-ho, -ho, z1)]),
        ("CON_Right", [( hi, -hi, z0), ( ho, -ho, z1), ( ho,  ho, z1), ( hi,  hi, z0)]),
    ]
    for pname, pts in panels:
        verts = [App.Vector(x, y, z) for x, y, z in pts]
        wire = Part.makePolygon(verts + [verts[0]])
        face = Part.Face(wire)
        add_shape(pname, face, COL_WOOD)
    ring_frame("CON_InletFrame",  CON_IN  + 2*FRAME_W, CON_IN,  FRAME_W, z0 - FRAME_W, COL_WOOD)
    ring_frame("CON_OutletFrame", CON_OUT + 2*FRAME_W, CON_OUT, FRAME_W, z1,            COL_WOOD)
    print("[1/6] Contraction done")
# ── Module 2: Honeycomb ──────────────────────────────────
def make_honeycomb():
    z0 = z_hc
    ring_frame("HC_Frame", HC_SIZE + 2*FRAME_W, HC_SIZE, HC_DEPTH, z0, COL_GRAY)
    pitch = HC_TUBE_OD
    n = int(HC_SIZE / pitch)
    start = -(n * pitch) / 2.0 + pitch / 2.0
    sample = [(start + i*(HC_SIZE/3), start + j*(HC_SIZE/3)) for i in range(3) for j in range(3)]
    shapes = []
    for cx, cy in sample:
        oc = Part.makeCylinder(HC_TUBE_OD/2, HC_DEPTH,      App.Vector(cx, cy, z0),      App.Vector(0,0,1))
        ic = Part.makeCylinder(HC_TUBE_ID/2, HC_DEPTH + 2,  App.Vector(cx, cy, z0 - 1),  App.Vector(0,0,1))
        shapes.append(oc.cut(ic))
    fused = shapes[0]
    for s in shapes[1:]:
        fused = fused.fuse(s)
    add_shape("HC_Tubes", fused, (0.70, 0.70, 0.90), 20)
    print("[2/6] Honeycomb done")
# ── Module 3: Slit Nozzle ────────────────────────────────
def make_nozzle():
    z0 = z_noz
    body = Part.makeBox(TS_INT, NOZZLE_BOX_H, NOZZLE_BOX_LEN,
                        App.Vector(-TS_INT/2, -NOZZLE_BOX_H/2, z0))
    slit = Part.makeBox(TS_INT + 2, NOZZLE_SLIT_H, NOZZLE_SLIT_W,
                        App.Vector(-TS_INT/2 - 1, -NOZZLE_SLIT_H/2,
                                   z0 + NOZZLE_BOX_LEN - NOZZLE_SLIT_W))
    chamber = Part.makeBox(TS_INT - 10, NOZZLE_BOX_H - 10, NOZZLE_BOX_LEN - 5,
                           App.Vector(-(TS_INT-10)/2, -(NOZZLE_BOX_H-10)/2, z0 + 2))
    nozzle = body.cut(slit).cut(chamber)
    add_shape("SLT_Nozzle", nozzle, COL_BLUE)
    port = Part.makeCylinder(4.0, 15.0,
                             App.Vector(0, -(NOZZLE_BOX_H/2 + 15),
                                        z0 + NOZZLE_BOX_LEN/2),
                             App.Vector(0, 1, 0))
    add_shape("SLT_Port", port, (0.20, 0.20, 0.20))
    print("[3/6] Slit Nozzle done")
# ── Module 4: Test Section ───────────────────────────────
def make_test_section():
    z0 = z_ts
    outer = Part.makeBox(TS_EXT, TS_EXT, TS_LEN, App.Vector(-TS_EXT/2, -TS_EXT/2, z0))
    inner = Part.makeBox(TS_INT, TS_INT, TS_LEN + 2, App.Vector(-TS_INT/2, -TS_INT/2, z0 - 1))
    add_shape("TS_AcrylicBox", outer.cut(inner), COL_ACRYLIC, 70)
    led = Part.makeBox(TS_INT - 10, 5, TS_LEN - 20,
                       App.Vector(-(TS_INT-10)/2, TS_INT/2 - 8, z0 + 10))
    add_shape("TS_LED", led, (1.0, 1.0, 0.5))
    bg = Part.makeBox(TS_INT - 10, 3, TS_LEN - 20,
                      App.Vector(-(TS_INT-10)/2, -TS_INT/2 + 5, z0 + 10))
    add_shape("TS_Background", bg, (0.05, 0.05, 0.05))
    post = Part.makeCylinder(5, TS_INT/2 - 5,
                             App.Vector(0, -TS_INT/2 + 5, z0 + TS_LEN/2),
                             App.Vector(0, 1, 0))
    add_shape("TS_WingMount", post, (0.3, 0.3, 0.3))
    chord = 80.0
    span  = TS_INT - 20.0
    thick = chord * 0.12
    pts = [App.Vector(chord/2 * math.cos(math.radians(i*10)),
                      thick/2 * math.sin(math.radians(i*10)),
                      z0 + TS_LEN/2) for i in range(36)]
    pts.append(pts[0])
    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    wing = face.extrude(App.Vector(0, 0, span))
    add_shape("TS_Wing_NACA0012", wing, (0.80, 0.80, 0.80))
    print("[4/6] Test Section done")
# ── Module 5: Diffuser ───────────────────────────────────
def make_diffuser():
    z0 = z_dif
    z1 = z0 + DIF_LEN
    hi = TS_INT / 2.0
    ho = DIF_OUT / 2.0
    panels = [
        ("DIF_Top",   [(-hi,  hi, z0), ( hi,  hi, z0), ( ho,  ho, z1), (-ho,  ho, z1)]),
        ("DIF_Bot",   [(-hi, -hi, z0), (-ho, -ho, z1), ( ho, -ho, z1), ( hi, -hi, z0)]),
        ("DIF_Left",  [(-hi, -hi, z0), (-hi,  hi, z0), (-ho,  ho, z1), (-ho, -ho, z1)]),
        ("DIF_Right", [( hi, -hi, z0), ( ho, -ho, z1), ( ho,  ho, z1), ( hi,  hi, z0)]),
    ]
    for pname, pts in panels:
        verts = [App.Vector(x, y, z) for x, y, z in pts]
        wire = Part.makePolygon(verts + [verts[0]])
        face = Part.Face(wire)
        add_shape(pname, face, COL_WOOD)
    ring_frame("DIF_OutletFrame", DIF_OUT + 2*FRAME_W, DIF_OUT, FRAME_W, z1, COL_WOOD)
    print("[5/6] Diffuser done")
# ── Module 6: Fan Box ────────────────────────────────────
def make_fan_box():
    z0 = z_fan
    outer = Part.makeBox(FB_SIZE + 2*FRAME_W, FB_SIZE + 2*FRAME_W, FB_LEN,
                         App.Vector(-(FB_SIZE + 2*FRAME_W)/2, -(FB_SIZE + 2*FRAME_W)/2, z0))
    inner = Part.makeBox(FB_SIZE, FB_SIZE, FB_LEN + 2,
                         App.Vector(-FB_SIZE/2, -FB_SIZE/2, z0 - 1))
    add_shape("FB_Frame", outer.cut(inner), COL_FAN)
    fan_z = z0 + (FB_LEN - FAN_T) / 2.0
    positions = [(-FB_SIZE/4, -FB_SIZE/4), (FB_SIZE/4, -FB_SIZE/4),
                 (-FB_SIZE/4,  FB_SIZE/4), (FB_SIZE/4,  FB_SIZE/4)]
    for idx, (fx, fy) in enumerate(positions):
        body = Part.makeBox(FAN_SIZE, FAN_SIZE, FAN_T,
                            App.Vector(fx - FAN_SIZE/2, fy - FAN_SIZE/2, fan_z))
        hole = Part.makeCylinder(FAN_SIZE*0.45, FAN_T + 2,
                                 App.Vector(fx, fy, fan_z - 1), App.Vector(0,0,1))
        disk = Part.makeCylinder(FAN_SIZE*0.45 - 2, FAN_T - 4,
                                 App.Vector(fx, fy, fan_z + 2), App.Vector(0,0,1))
        hub  = Part.makeCylinder(10, FAN_T,
                                 App.Vector(fx, fy, fan_z), App.Vector(0,0,1))
        fan  = body.cut(hole).fuse(disk).fuse(hub)
        add_shape("FB_Fan_" + str(idx+1), fan, COL_DARK)
    grill = Part.makeBox(FB_SIZE, FB_SIZE, 3,
                         App.Vector(-FB_SIZE/2, -FB_SIZE/2, z0 + FB_LEN))
    for gx in range(-3, 4):
        cut = Part.makeBox(10, FB_SIZE + 2, 5,
                           App.Vector(gx*30 - 5, -FB_SIZE/2 - 1, z0 + FB_LEN - 1))
        grill = grill.cut(cut)
    add_shape("FB_Grill", grill, (0.60, 0.60, 0.60))
    print("[6/6] Fan Box done")
# ── Smoke System ─────────────────────────────────────────
def make_smoke():
    z0 = z_ts
    add_shape("SMK_Hum1",     Part.makeBox(80, 80, 100, App.Vector(TS_EXT/2+30, -40, z0+50)),   COL_SMOKE)
    add_shape("SMK_Hum2",     Part.makeBox(80, 80, 100, App.Vector(TS_EXT/2+30, -40, z0+200)),  COL_SMOKE)
    add_shape("SMK_Pump",     Part.makeBox(60, 40,  50, App.Vector(TS_EXT/2+30, -20, z0+160)),  (0.80, 0.30, 0.20))
    add_shape("SMK_Manifold", Part.makeBox(120, 20, 15, App.Vector(TS_EXT/2+25, -10, z0+130)),  (0.70, 0.70, 0.10))
    print("[+] Smoke system done")
# ── Airflow Arrows ───────────────────────────────────────
def make_arrows():
    for i, az in enumerate([z_con + CON_LEN*0.3, z_ts + TS_LEN*0.5, z_dif + DIF_LEN*0.7]):
        shaft = Part.makeCylinder(3, 50, App.Vector(0, -TS_EXT-40, az),      App.Vector(0,0,1))
        tip   = Part.makeCone(8, 0, 20, App.Vector(0, -TS_EXT-40, az + 50),  App.Vector(0,0,1))
        add_shape("Arrow_" + str(i+1), shaft.fuse(tip), COL_GREEN)
    print("[+] Arrows done")
# ── Run ──────────────────────────────────────────────────
print("=" * 50)
print("PROJECT AEROVIEW - Building modules...")
print("=" * 50)
make_contraction()
make_honeycomb()
make_nozzle()
make_test_section()
make_diffuser()
make_fan_box()
make_smoke()
make_arrows()
doc.recompute()
total = z_fan + FB_LEN
print("=" * 50)
print("All done! Total length: " + str(total) + " mm")
print("Airflow direction: +Z axis")
print("=" * 50)
try:
    Gui.SendMsgToActiveView("ViewFit")
    Gui.activeDocument().activeView().viewIsometric()
except:
    pass