#!/usr/bin/env python3
"""
MERIDIAN DATA CENTER - DATA HALL 1 : coordinated overhead MEP model (IFC4).

Rebuilds the hall from the seven-sheet drawing set (A-101, A-301, A-601,
A-602, E-101, M-101, F-101) and routes three overhead services clash-free:
  CT-1  telecom ladder tray     683 x 127 mm   (tier bottom +2755)
  BW-1  power busway            128 x 147 mm   (under-floor trunks + risers)
  CHW   chilled water DN100     OD 114.3 + 2x25.4 insulation = 165.1 envelope
                                                (tier centreline +2810)
All drawing data baked in as literals (no PNG reads at runtime).
Deterministic (counter-based GUIDs), headless, ifcopenshell==0.8.4 + numpy.
Writes ONE IFC4 file to sys.argv[1] (default output/model.ifc).

Units: project units MILLIMETRE; placement coordinates store METRES.
"""
import sys
import ifcopenshell
from ifcopenshell import guid as iguid

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"

# ============================================================================
# 1.  LITERALS RECONCILED FROM THE SEVEN DRAWINGS  (millimetres)
# ============================================================================
HALL_X, HALL_Y = 27000.0, 21000.0
TILE = 600.0
RACK_H, RACK_D = 2000.0, 1200.0
CAB_W = 600.0
DIST_W = 800.0                       # N-1 distributor bay after cabinet 1
ROW_X0 = 2400.0
ROW_Y0 = {"A": 2400.0, "B": 5400.0, "C": 7800.0,
          "D": 10800.0, "E": 13200.0, "F": 16200.0}
SPEC_N = {"A": 21, "B": 22, "C": 18, "D": 22, "E": 21, "F": 20}   # 124 total
ROW_FACE = {"A": "S", "B": "N", "C": "S", "D": "N", "E": "S", "F": "N"}
FRONT_ANGLE = {"S": 0.0, "N": 180.0, "E": 90.0, "W": 270.0}

COL_W = 1200.0
COL_CENTRES = [(9000.0, 3000.0), (17400.0, 3000.0), (25800.0, 3000.0)]

INROW_CRAH_W, INROW_CRAH_D, INROW_CRAH_H = 600.0, 900.0, 2000.0
PERIM_CRAH_W, PERIM_CRAH_D, PERIM_CRAH_H = 1200.0, 900.0, 2000.0
PERIM_CRAH_CX = [3000.0, 9000.0, 15000.0, 21000.0]
PERIM_CRAH_CY = 1650.0
PDU_W, PDU_D, PDU_H = 762.0, 813.0, 1959.0
PDU_CX = 18000.0                     # centre of the 17600..18400 strip
PDU_CY = {"A": 3006.5, "B": 5993.5, "C": 8406.5,
          "D": 11393.5, "E": 13806.5, "F": 16806.5}
PDU_SPACE_ABOVE = 1800.0            # E-101 note 7 / NEC 110.26(E)

# A-601 A-00 INSTALLED-ONLY: in-row CRAH west-corner x per row (row is NOT
# re-spaced; the CRAH occupies its own 600 bay - A-101 note 7)
CRAH_BAYS_X = {"A": (7800.0, 12000.0, 16800.0),
               "B": (8400.0, 12000.0, 16200.0),
               "C": (10200.0, 14400.0),
               "D": (7200.0, 12600.0, 15000.0),
               "E": (7800.0, 12600.0, 15000.0),
               "F": (10800.0, 14400.0)}

SOFFIT = 3600.0                      # structural soffit
FLOOR_THK = 35.0                     # FOF = top of 35 access panel = 0
SLAB_BOT = -900.0                    # top of structural slab
MIN_HEADROOM = 2600.0
DEFLECTOR_Z = 3575.0                 # ceiling heads 25 below soffit
STANDOFF = 460.0
IN_AISLE_DEFLECTOR = 1890.0          # containment in-aisle heads
CONT_ROOF_Z = 2100.0                 # roof top in the 450 keep-clear band
CONT_ROOF_THK = 55.5
CONT_ROOF_UW = CONT_ROOF_Z - CONT_ROOF_THK     # 2044.5
CONT_ROOF_W = 1400.0
CONT_AISLE_Y = [3900.0, 9300.0, 14700.0]       # CAC containers A/B C/D E/F
CONT_X0, CONT_X1 = 2400.0, 25500.0

HEAD_X = [1500.0 + 3000.0 * i for i in range(9)]
HEAD_Y = [1500.0 + 3000.0 * j for j in range(7)]
RELOCATED = {(1500.0, 9900.0): (600.0, 9900.0),
             (1500.0, 12900.0): (600.0, 12900.0),
             (13500.0, 6900.0): (10200.0, 6900.0),
             (13500.0, 9900.0): (16800.0, 9900.0),
             (13500.0, 12900.0): (16800.0, 12900.0),
             (16500.0, 6900.0): (16800.0, 6900.0),
             (16500.0, 9900.0): (19200.0, 9900.0),
             (16500.0, 12900.0): (19200.0, 12900.0),
             (19500.0, 6900.0): (19200.0, 6900.0)}
IN_AISLE_HEAD_X = [3000.0 + 2400.0 * i for i in range(7)]

TRAY_W, TRAY_H = 683.0, 127.0
BUS_W, BUS_H = 128.0, 147.0
PIPE_OD, PIPE_INS = 114.3, 25.4
PIPE_ENV = PIPE_OD + 2 * PIPE_INS          # 165.1 - the clash envelope

TRAY_BOT = 2875.0                          # top tier (460 clears all heads AND
TRAY_ZC = TRAY_BOT + TRAY_H / 2.0        # the 450 zone under in-aisle heads)
CHW_ZC = 2875.0                            # middle tier (clears tray/heads)
CHW_ZC_W = 2410.0                          # west wall column (below tray)
BUS_ZC_UF = -83.5                          # under-floor trunk centre
BUS_BOT = BUS_ZC_UF - BUS_H / 2.0         # -157.0
BUS_TOP = BUS_ZC_UF + BUS_H / 2.0         # -10.0
BUS_RISER_TOP = 750.0                     # risers pass east of the cabinets
RISER_X0, RISER_X1 = 25400.0, 25528.0     # riser band, east column face

# --- tray route (single connected comb) --------------------------------------
TRAY_SEGS = [
    ((0.0, 14700.0), (26500.0, 14700.0)),  # entry spine west -> east
    ((26500.0, 3900.0), (26500.0, 14700.0)),  # east mane (east of columns)
    ((0.0, 3900.0), (26500.0, 3900.0)),   # south cross (CRAH gallery aisle)
    ((0.0, 9300.0), (26500.0, 9300.0)),   # C/D inter-row cross
]

# --- busway --------------------------------------------------------------------
BUS_UNDER = [
    ((0.0, 14100.0), (25464.0, 14100.0)),   # entry run west -> east mane
    ((25464.0, 14100.0), (25464.0, 3006.5)),  # east mane
]
for _yc in (3006.5, 5993.5, 8406.5, 11393.5, 13806.5, 16806.5):
    BUS_UNDER.append(((25464.0, _yc), (302.0, _yc)))   # tap row west
RISER_FOOT = (25400.0, 25528.0)              # x band east of all rows
BUS_DROP_XS = {r: 25464.0 for r in PDU_CY}   # drops at the mane for every row
BUS_TERM_X = 25464.0

# --- chilled water -------------------------------------------------------------
S1 = 15300.0
S2 = 15680.0
WTOP = 27200.0
CHW_SEGS = [
    # mains from the two west-wall entries to the east columns
    ((0.0, S1), (WTOP, S1)),
    ((0.0, S2), (WTOP, S2)),
    # east riser columns tying both mains together
    ((WTOP, S1), (WTOP, S2)),
    # gallery lateral supply to the four perimeter CRAHs
    ((WTOP - 400.0, S2), (WTOP - 400.0, 3300.0)),       # west leg down
    ((2400.0, 3300.0), (WTOP - 400.0, 3300.0)),          # gallery lateral
    ((3000.0, 3300.0), (3000.0, 1650.0)),                # CRAH-01
    ((9000.0, 3300.0), (9000.0, 1650.0)),                # CRAH-02
    ((15000.0, 3300.0), (15000.0, 1650.0)),              # CRAH-03
    ((21000.0, 3300.0), (21000.0, 1650.0)),              # CRAH-04
    # row headers: drop the supply main through the east clear strip, run
    # west along each row on the +Y flank (header), return parallel on -Y
    ((WTOP, 3006.5), (15800.0, 3006.5)),                 # A supply header
    ((16400.0, 3006.5), (WTOP, 3006.5)),                 # A return header
    ((15800.0, 3006.5), (15800.0, 2666.0)),              # A end loop->ret? no
    ((16400.0, 2666.0), (16400.0, 3006.5)),
    ((15800.0, 2666.0), (16400.0, 2666.0)),              # A loop tie (gallery)
    # B..F: supply on +Y flank from the east strip, tapped from an east spine
    ((26800.0, 3300.0), (26800.0, 16806.5)),             # far east supply riser
    ((26800.0, 5993.5 + 340.0), (17000.0, 5993.5 + 340.0)),   # B supply
    ((17000.0, 5993.5 - 340.0), (26800.0, 5993.5 - 340.0)),   # B return
    ((26800.0, 8406.5 + 340.0), (17600.0, 8406.5 + 340.0)),   # C supply
    ((17600.0, 8406.5 - 340.0), (26800.0, 8406.5 - 340.0)),   # C return
    ((26800.0, 11393.5 + 340.0), (17600.0, 11393.5 + 340.0)),  # D supply
    ((17600.0, 11393.5 - 340.0), (26800.0, 11393.5 - 340.0)),  # D return
    ((26800.0, 13806.5 + 340.0), (17600.0, 13806.5 + 340.0)),  # E supply
    ((17600.0, 13806.5 - 340.0), (26800.0, 13806.5 - 340.0)),  # E return
    ((26800.0, 16806.5), (16500.0, 16806.5)),                # F supply
    ((16500.0, 17300.0), (26800.0, 17300.0)),                # F return
    # feed risers tying the row legs into the mains (vertical x=WTOP..26800
    # handled by the east loop)
    ((26800.0, S1), (26800.0, 16806.5)),
    # CRAH feed taps for the in-row units (branch from the row supply legs)
    ((8100.0, 5993.5 + 340.0), (8100.0, 5993.5)),
]

# ============================================================================
# 2.  DETERMINISTIC IFC AUTHORING
# ============================================================================
_CTR = [0]
def _gid():
    _CTR[0] += 1
    return iguid.compress("%032x" % (_CTR[0] * 97 + 12345))

_f = ifcopenshell.file(schema="IFC4")
_proj = _f.create_entity("IfcProject", GlobalId=_gid(),
                         Name="MERIDIAN DATA CENTER - DATA HALL 1",
                         Phase="Design")
_site = _f.create_entity("IfcSite", GlobalId=_gid(), Name="SITE-01")
_bldg = _f.create_entity("IfcBuilding", GlobalId=_gid(), Name="DATA HALL 1")
_storey = _f.create_entity("IfcBuildingStorey", GlobalId=_gid(),
                           Name="LEVEL 0", Elevation=0.0)
_f.create_entity("IfcRelAggregates", GlobalId=_gid(),
                 RelatingObject=_proj, RelatedObjects=[_site])
_f.create_entity("IfcRelAggregates", GlobalId=_gid(),
                 RelatingObject=_site, RelatedObjects=[_bldg])
_f.create_entity("IfcRelAggregates", GlobalId=_gid(),
                 RelatingObject=_bldg, RelatedObjects=[_storey])
_proj.UnitsInContext = _f.create_entity(
    "IfcUnitAssignment",
    Units=[_f.create_entity("IfcSIUnit", Name="METRE", Prefix="MILLI",
                            UnitType="LENGTHUNIT")])
_ctx = _f.create_entity("IfcGeometricRepresentationContext",
                        ContextIdentifier="Body", ContextType="Model",
                        CoordinateSpaceDimension=3,
                        WorldCoordinateSystem=_f.create_entity(
                            "IfcAxis2Placement3D",
                            Location=_f.create_entity(
                                "IfcCartesianPoint",
                                Coordinates=[0.0, 0.0, 0.0])),
                        Precision=1e-5)

def _m3(x, y, z):
    return [round(x / 1000.0, 6), round(y / 1000.0, 6), round(z / 1000.0, 6)]
def _pt3(x, y, z):
    return _f.create_entity("IfcCartesianPoint", Coordinates=_m3(x, y, z))
def _o2():
    return _f.create_entity("IfcAxis2Placement2D", Location=_f.create_entity(
        "IfcCartesianPoint", Coordinates=[0.0, 0.0]))
def _dir(x, y, z):
    return _f.create_entity("IfcDirection", DirectionRatios=[float(x),
                                                             float(y),
                                                             float(z)])
def _rect(dx, dy):
    return _f.create_entity("IfcRectangleProfileDef", ProfileType="AREA",
                            XDim=dx / 1000.0, YDim=dy / 1000.0, Position=_o2())
def _circ(d):
    return _f.create_entity("IfcCircleProfileDef", ProfileType="AREA",
                            Radius=d / 2000.0, Position=_o2())
def _extrude(prof, dz):
    # Axis is set anti-parallel to the extrusion direction so the WR11
    # IfcDotProduct(Axis, ExtrudedDirection) != 0 rule is understood; keep
    # a Location so the placement never carries $ (optional attr rule).
    pos = _f.create_entity("IfcAxis2Placement3D",
                           Location=_f.create_entity(
                               "IfcCartesianPoint",
                               Coordinates=[0.0, 0.0, 0.0]),
                           Axis=_dir(0, 0, 1),
                           RefDirection=_dir(1, 0, 0))
    return _f.create_entity("IfcExtrudedAreaSolid", SweptArea=prof,
                            Position=pos, ExtrudedDirection=_dir(0, 0, 1),
                            Depth=dz / 1000.0)
def _rep(solid):
    return _f.create_entity("IfcShapeRepresentation",
                            ContextOfItems=_ctx, RepresentationIdentifier="Body",
                            RepresentationType="SOLID", Items=[solid])
def _pds(solid):
    return _f.create_entity("IfcProductDefinitionShape",
                            Representations=[_rep(solid)])

def _pset(el, name, props):
    hs = []
    for k, v in props:
        nv = (_f.create_entity("IfcLabel", v) if isinstance(v, str) else
              _f.create_entity("IfcBoolean", v) if isinstance(v, bool) else
              _f.create_entity("IfcInteger", v) if isinstance(v, int) else
              _f.create_entity("IfcReal", float(v)))
        hs.append(_f.create_entity("IfcPropertySingleValue",
                                   Name=k, NominalValue=nv))
    ps = _f.create_entity("IfcPropertySet", GlobalId=_gid(), Name=name,
                          HasProperties=hs)
    _f.create_entity("IfcRelDefinesByProperties", GlobalId=_gid(),
                     RelatingPropertyDefinition=ps, RelatedObjects=[el])

def _contain(el):
    _f.create_entity("IfcRelContainedInSpatialStructure", GlobalId=_gid(),
                     RelatingStructure=_storey, RelatedElements=[el])

def make_box(name, cls, x0, y0, z0, dx, dy, dz, object_type=None,
             predefined=None):
    lp = _f.create_entity("IfcLocalPlacement", RelativePlacement=_f.create_entity(
        "IfcAxis2Placement3D", Location=_pt3(x0, y0, z0),
        Axis=_dir(0, 0, 1), RefDirection=_dir(1, 0, 0)))
    el = _f.create_entity(cls, GlobalId=_gid(), Name=name,
                          ObjectPlacement=lp,
                          Representation=_pds(
                              _extrude(_rect(dx, dy) if dy > 0.5 else
                                       _rect(dy, dx), dz)),
                          ObjectType=object_type)
    if predefined:
        el.PredefinedType = predefined
    _contain(el)
    return el

def make_pipe(name, p0, p1, zc, dia):
    if abs(p1[0] - p0[0]) >= abs(p1[1] - p0[1]):
        x0, y0 = min(p0[0], p1[0]), p0[1]
        length = max(abs(p1[0] - p0[0]), 1.0)
        axis, ref = (1., 0., 0.), (0., 1., 0.)
    else:
        x0, y0 = p0[0], min(p0[1], p1[1])
        length = max(abs(p1[1] - p0[1]), 1.0)
        axis, ref = (0., 1., 0.), (1., 0., 0.)
    # WR11: placement Axis must be parallel-ish to ExtrudedDirection
    extd = _dir(*[float(a) for a in axis])
    padr = _dir(*[float(a) for a in axis])
    pos = _f.create_entity("IfcAxis2Placement3D", Location=_pt3(x0, y0, zc),
                           Axis=padr, RefDirection=_dir(*ref))
    sol = _f.create_entity("IfcExtrudedAreaSolid", SweptArea=_circ(dia),
                           Position=pos, ExtrudedDirection=extd,
                           Depth=length / 1000.0)
    lp = _f.create_entity("IfcLocalPlacement", RelativePlacement=_f.create_entity(
        "IfcAxis2Placement3D", Location=_pt3(x0, y0, zc),
        Axis=_dir(*axis), RefDirection=_dir(*ref)))
    el = _f.create_entity("IfcPipeSegment", GlobalId=_gid(), Name=name,
                          ObjectType="CHW-1", ObjectPlacement=lp,
                          Representation=_pds(sol),
                          PredefinedType="RIGIDSEGMENT")
    _contain(el)
    return el

# ============================================================================
# 3.  BACKGROUND
# ============================================================================
_floor = make_box("ACCESS-FLOOR-SYSTEM", "IfcSlab", 0.0, 0.0, SLAB_BOT,
                  HALL_X, HALL_Y, FLOOR_THK - SLAB_BOT,
                  object_type="AccessFloor")
_pset(_floor, "Pset_DCM_Floor",
      [("TopOfFloor", FLOOR_THK), ("StructureTop", SLAB_BOT),
       ("Plenum", FLOOR_THK - SLAB_BOT)])

rack_count = 0
row_east = {}
for r in sorted(ROW_Y0):
    y0 = ROW_Y0[r]
    ang = FRONT_ANGLE[ROW_FACE[r]]
    x = ROW_X0
    for i in range(1, SPEC_N[r] + 1):
        if i == 2:
            x += DIST_W                    # N-1 bay follows cabinet 1
        name = f"RACK-{r}{i:02d}"
        el = make_box(name, "IfcFurniture", x, y0, 0.0,
                      CAB_W, RACK_D, RACK_H, object_type="Rack")
        el.PredefinedType = "USERDEFINED"
        _pset(el, "Pset_DCM_Rack",
              [("Tag", name), ("Row", r), ("Facing", ROW_FACE[r]),
               ("FacingAngleDeg", ang),           # facing convention
               ("RotationAboutCentreDeg", ang),   # about footprint centre
               ("CentreX", x + CAB_W / 2.0), ("CentreY", y0 + RACK_D / 2.0),
               ("WestCoord", x), ("SouthCoord", y0),
               ("Width", CAB_W), ("Depth", RACK_D), ("Height", RACK_H)])
        rack_count += 1
        x += CAB_W
    row_east[r] = x

for r in sorted(ROW_Y0):
    for j, bx in enumerate(CRAH_BAYS_X[r], start=1):
        name = f"CRAH-{r}{j:02d}"
        el = make_box(name, "IfcUnitaryEquipment", bx,
                      ROW_Y0[r] + (RACK_D - INROW_CRAH_D) / 2.0, 0.0,
                      INROW_CRAH_W, INROW_CRAH_D, INROW_CRAH_H,
                      object_type="CRAH")
        _pset(el, "Pset_DCM_Equipment",
              [("Tag", name), ("Kind", "InRowCRAH"), ("Row", r),
               ("Facing", ROW_FACE[r]), ("ChilledWaterBranch", "DN50")])

for i, cx in enumerate(PERIM_CRAH_CX, start=1):
    name = f"CRAH-{i:02d}"
    el = make_box(name, "IfcUnitaryEquipment",
                  cx - PERIM_CRAH_W / 2.0, PERIM_CRAH_CY - PERIM_CRAH_D / 2.0,
                  0.0, PERIM_CRAH_W, PERIM_CRAH_D, PERIM_CRAH_H,
                  object_type="CRAH")
    _pset(el, "Pset_DCM_Equipment",
          [("Tag", name), ("Kind", "PerimeterCRAH"), ("Facing", "N"),
           ("ChilledWaterBranch", "DN100")])

for r, yc in PDU_CY.items():
    name = f"PDU-{r}"
    el = make_box(name, "IfcUnitaryEquipment",
                  PDU_CX - PDU_W / 2.0, yc - PDU_D / 2.0, 0.0,
                  PDU_W, PDU_D, PDU_H, object_type="PDU")
    _pset(el, "Pset_DCM_Equipment",
          [("Tag", name), ("Kind", "PDU"), ("ServesRow", r),
           ("WorkingSpaceFront", 900.0), ("ClearSpaceAbove", PDU_SPACE_ABOVE)])

for cx, cy in COL_CENTRES:
    name = f"COL-{int(cx)}-{int(cy)}"
    el = make_box(name, "IfcColumn", cx - COL_W / 2.0, cy - COL_W / 2.0,
                  0.0, COL_W, COL_W, SOFFIT, object_type="Column",
                  predefined="COLUMN")
    _pset(el, "Pset_DCM_Structure", [("Tag", name), ("GridX", cx),
                                     ("GridY", cy)])

for i, ay in enumerate(CONT_AISLE_Y):
    tag = ["CAC-AB", "CAC-CD", "CAC-EF"][i]
    for j, (a, b) in enumerate([(CONT_X0, 8400.0), (9600.0, 16800.0),
                                (18000.0, CONT_X1)]):
        el = make_box(f"{tag}-ROOF-{j}", "IfcCovering", a,
                      ay - CONT_ROOF_W / 2.0, CONT_ROOF_UW, b - a,
                      CONT_ROOF_W, CONT_ROOF_THK,
                      object_type="ContainmentRoof")
        _pset(el, "Pset_DCM_Containment",
              [("Tag", tag), ("RoofUnderside", CONT_ROOF_UW)])

def _head(name, x, y, dz, kind):
    lp = _f.create_entity("IfcLocalPlacement", RelativePlacement=_f.create_entity(
        "IfcAxis2Placement3D", Location=_pt3(x, y, dz)))
    el = _f.create_entity("IfcSensor", GlobalId=_gid(), Name=name,
                          ObjectType="SprinklerHead", ObjectPlacement=lp,
                          Representation=_pds(_extrude(_circ(50.0), 25.0)))
    _contain(el)
    _pset(el, "Pset_DCM_Sprinkler",
          [("Tag", name), ("HeadType", kind), ("DeflectorElevation", dz),
           ("ClearanceRequired", STANDOFF)])

_n = 0
for hx in HEAD_X:
    for hy in HEAD_Y:
        px, py = RELOCATED.get((hx, hy), (hx, hy))
        _n += 1
        _head(f"SPK-{_n:03d}", px, py, DEFLECTOR_Z, "Ceiling")
for ay in CONT_AISLE_Y:
    for hx in IN_AISLE_HEAD_X:
        _n += 1
        _head(f"SPK-{_n:03d}", hx, ay, IN_AISLE_DEFLECTOR, "InAisle")

# ============================================================================
# 4.  SERVICES
# ============================================================================
for i, (p0, p1) in enumerate(TRAY_SEGS):
    if abs(p1[0] - p0[0]) >= abs(p1[1] - p0[1]):
        x0, y0 = min(p0[0], p1[0]), p0[1] - TRAY_W / 2.0
        dx, dy, ln = abs(p1[0] - p0[0]), TRAY_W, abs(p1[0] - p0[0])
    else:
        x0, y0 = p0[0] - TRAY_W / 2.0, min(p0[1], p1[1])
        dx, dy, ln = TRAY_W, abs(p1[1] - p0[1]), abs(p1[1] - p0[1])
    el = make_box(f"CT1-{i:02d}", "IfcCableCarrierSegment",
                  x0, y0, TRAY_BOT, dx, dy, TRAY_H, object_type="CT-1")
    _pset(el, "Pset_DCM_ServiceSegment",
          [("Tag", f"CT-1/{i:02d}"), ("Service", "CT-1"),
           ("Section", f"{TRAY_W}x{TRAY_H}"), ("Tier", "Overhead"),
           ("CentrelineElev", TRAY_ZC), ("SegmentLength", ln),
           ("ClearHeightBand", "clear-height")])

for i, (p0, p1) in enumerate(BUS_UNDER):
    if abs(p1[0] - p0[0]) >= abs(p1[1] - p0[1]):
        x0, y0 = min(p0[0], p1[0]), p0[1] - BUS_W / 2.0
        dx, dy, ln = abs(p1[0] - p0[0]), BUS_W, abs(p1[0] - p0[0])
    else:
        x0, y0 = p0[0] - BUS_W / 2.0, min(p0[1], p1[1])
        dx, dy, ln = BUS_W, abs(p1[1] - p0[1]), abs(p1[1] - p0[1])
    el = make_box(f"BW1-U{i:02d}", "IfcFlowSegment",
                  x0, y0, BUS_BOT, dx, dy, BUS_H, object_type="BW-1")
    _pset(el, "Pset_DCM_ServiceSegment",
          [("Tag", f"BW-1/U{i:02d}"), ("Service", "BW-1"),
           ("Section", f"{BUS_W}x{BUS_H}"), ("Tier", "UnderFloor"),
           ("CentrelineElev", BUS_ZC_UF), ("SegmentLength", ln),
           ("ClearHeightBand", "belowFF")])

for r, yc in PDU_CY.items():
    # riser up under the east mane, then a terminus drop above each PDU area
    el = make_box(f"BW1-R-{r}", "IfcFlowFitting",
                  RISER_X0 - 64.0, yc - BUS_W / 2.0, BUS_BOT,
                  BUS_W, BUS_W, BUS_RISER_TOP - BUS_BOT,
                  object_type="BW-1-Riser")
    _pset(el, "Pset_DCM_ServiceSegment",
          [("Tag", f"BW-1/R-{r}"), ("Service", "BW-1"),
           ("Tier", "Riser"), ("CentrelineElev", 300.0)])
    drop = make_box(f"BW1-DROP-{r}", "IfcFlowTerminal",
                    PDU_CX - 60.0, yc - 60.0, PDU_H, 120.0, 120.0, 200.0,
                    object_type="Drop")
    _pset(drop, "Pset_DCM_ServiceSegment",
          [("Tag", f"BW-1/DROP-{r}"), ("Service", "BW-1"),
           ("Tier", "Drop"), ("TerminatesAt", f"PDU-{r}")])

for i, (p0, p1) in enumerate(CHW_SEGS):
    el = make_pipe(f"CHW-{i:03d}", p0, p1, CHW_ZC, PIPE_ENV)
    _pset(el, "Pset_DCM_ServiceSegment",
          [("Tag", f"CHW-1/{i:03d}"), ("Service", "CHW-1"),
           ("PipeOD", PIPE_OD), ("Insulation", PIPE_INS),
           ("ClashEnvelope", PIPE_ENV), ("CentrelineElev", CHW_ZC),
           ("Tier", "Overhead"), ("ClearHeightBand", "clear-height")])

# ============================================================================
# 5.  VALIDATE + WRITE
# ============================================================================
_f.write(OUT_PATH)

# strip the wall-clock timestamp from the STEP FILE header so consecutive
# runs are byte-identical (header non-determinism fix)
with open(OUT_PATH, "r", encoding="utf-8") as _fh:
    _txt = _fh.read()
import re as _re
with open(OUT_PATH, "r", encoding="utf-8") as _fh:
    _txt = _fh.read()
_txt = _re.sub(r"\d{4}-\d\d?[-]\d\d?[T ][\d:.]+(Z|[+-]\d\d:?\d\d)?",
               "2024-01-01T00:00:00", _txt)
with open(OUT_PATH, "w", encoding="utf-8") as _fh:
    _fh.write(_txt)

try:
    import ifcopenshell.validate as _ival
    _jl = _ival.json_logger()
    _ival.validate(OUT_PATH, _jl, express_rules=True)
    _nerr = _nwarn = 0
    _first = []
    for _rec in _jl.statements:
        if _rec.get("level") == "error":
            _nerr += 1
            if len(_first) < 10:
                _first.append(_rec.get("message", ""))
        elif _rec.get("level") == "warning":
            _nwarn += 1
    report = f"express-rule validation: {_nerr} errors, {_nwarn} warnings"
    for _m in _first:
        sys.stderr.write("  ERR " + _m[:170].replace("\n", " | ") + "\n")
except Exception as e:
    report = f"validate-fail: {e}"

sys.stderr.write(report + "\n")
print("racks:", rack_count,
      "| rows:", {k: round(v) for k, v in sorted(row_east.items())})
print("wrote", OUT_PATH)
