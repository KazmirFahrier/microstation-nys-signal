"""MicroStation builder: runs inside MicroStation (python load) on the active design file.

Reads C:/Users/Public/MSTN/job.json: {"json": <element file>, "model": <model name>, "refs": [<dgn>, ...]}
Sets survey-foot working units and annotation scale 1"=20', creates levels by discipline, builds the
elements and cells, tags cells and conduit with a NYSDOT pay-item Item Type, attaches references,
writes an item report and saves.
"""
import json, math, traceback
LOG = r"C:\Users\Public\MSTN\build.log"
def log(m):
    import time as _t
    for _i in range(100):
        try:
            with open(LOG, "a") as f:
                f.write(str(m) + "\n")
            return
        except OSError:
            _t.sleep(0.1)

from MSPyBentley import *
from MSPyECObjects import *
from MSPyBentleyGeom import *
from MSPyDgnPlatform import *
from MSPyDgnView import *
from MSPyMstnPlatform import *

SFT = 1200.0 / 3937.0  # US survey foot in meters


def setup_units(model, annot=240.0):
    mi = model.GetModelInfo()
    mu = UnitDefinition.GetStandardUnit(StandardUnit.eEnglishSurveyFeet)
    su = UnitDefinition.GetStandardUnit(StandardUnit.eEnglishSurveyInches)
    st = mi.SetWorkingUnits(mu, su)
    mi.SetLinearPrecision(PrecisionFormat.eDecimal2Places) if hasattr(PrecisionFormat, "eDecimal2Places") else None
    try:
        mi.SetAnnotationScaleFactor(annot)
        mi.SetIsUseAnnotationScaleOn(True)
    except Exception as e:
        log("annot scale: %s" % e)
    model.SetModelInfo(mi)
    model.SaveModelSettings()
    uor = model.GetModelInfo().GetUorPerMeter() * SFT
    log("units set %s, uor/ft %.4f, master=%s" % (st, uor, model.GetModelInfo().GetMasterUnit().GetLabel()))
    return uor


def make_levels(dgnfile, levels):
    flc = dgnfile.GetLevelCache()
    ids = {}
    for name, (color, weight, style, desc) in levels.items():
        lh = flc.GetLevelByName(name)
        if not lh.IsValid():
            lh = flc.CreateLevel(name, LEVEL_NULL_CODE, LEVEL_NULL_ID)
            for fn, args in (("SetByLevelColor", (LevelDefinitionColor(color, dgnfile),)),
                             ("SetByLevelWeight", (weight,)),
                             ("SetDescription", (desc,))):
                try:
                    getattr(lh, fn)(*args)
                except Exception as e:
                    log("level %s %s: %s" % (name, fn, e))
        ids[name] = lh.GetLevelId()
    flc.Write()
    log("levels: %d" % len(ids))
    return ids



# Custom conduit line styles: dash patterns given in plotted inches, stored in the file's master units
LINESTYLES = {
    "NYS Signal Conduit": [(True, 0.25), (False, 0.06), (True, 0.06), (False, 0.06)],
    "NYS Lighting Conduit": [(True, 0.25), (False, 0.06), (True, 0.06), (False, 0.06), (True, 0.06), (False, 0.06)],
}


def make_linestyles(dgnfile, per_inch):
    """Create the custom conduit line styles in the file (if missing) and return {name: style number}.
    per_inch = master units per plotted inch (20 for a 1"=20' plan in feet, 1 for a sheet in inches)."""
    nums = {}
    for name, strokes in LINESTYLES.items():
        try:
            mp = LineStyleManager.GetLineStyleMap(dgnfile)
            if mp is None or mp.GetLineStyleEntry(name) is None:
                lc = LsComponent.CreateLineCodeComponent(name)
                for dash, length in strokes:
                    lc.AppendStroke(LsStrokeData.Create(dash, length * per_inch))
                st1 = lc.AddToDgn(dgnfile)
                ls = LineStyleHandle.Create(name)
                ls.SetUnitsType(LsUnit.eMaster)
                ls.SetComponent(lc)
                st2 = ls.AddToDgn(dgnfile)
                log("line style %s: component %s, style %s" % (name, st1, st2))
            nums[name] = LineStyleManager.GetNumberFromName(name, dgnfile, True)
        except Exception as e:
            log("line style %s failed: %s" % (name, e))
    log("line styles %s" % nums)
    return nums

class Builder:
    def __init__(self, model, uor, levels, data):
        self.m, self.k, self.lv, self.cells = model, uor, levels, data["cells"]
        self.font = DgnFontManager.GetDefaultTrueTypeFont()
        for fname in ("Arial", "Arial Narrow"):
            try:
                f = DgnFontManager.FindSystemFont(fname)
                if f is not None:
                    self.font = f
                    break
            except Exception:
                pass
        self.levels_data = data["levels"]

    def P(self, x, y):
        return DPoint3d(x * self.k, y * self.k, 0)

    def symb(self, eeh, lv):
        ps = ElementPropertiesSetter()
        ps.SetLevel(self.lv.get(lv, 64))
        ps.SetColor(0xFFFFFFFF)   # by level
        ps.SetWeight(0xFFFFFFFF)  # by level
        st = self.levels_data.get(lv, [0, 0, 0])[2]
        if isinstance(st, str):
            st = getattr(self, "styles", {}).get(st, 2)
        ps.SetLinestyle(st, None)
        ps.Apply(eeh)

    def prim(self, d, xf=None):
        """Create one primitive. xf = (ox, oy, rot_deg) places block-local geometry."""
        def T(x, y):
            if xf is None:
                return self.P(x, y)
            ox, oy, r = xf[:3]
            k = xf[3] if len(xf) > 3 else 1.0
            a = math.radians(r)
            return self.P(ox + k * (x * math.cos(a) - y * math.sin(a)), oy + k * (x * math.sin(a) + y * math.cos(a)))
        rot0 = xf[2] if xf else 0.0
        eeh = EditElementHandle()
        t = d["t"]
        if t == "line":
            (a, b) = d["p"]
            LineHandler.CreateLineElement(eeh, None, DSegment3d(T(*a), T(*b)), False, self.m)
        elif t in ("lstr", "shape"):
            pts = [T(*p) for p in d["p"]]
            if t == "shape":
                pts.append(pts[0])
                ShapeHandler.CreateShapeElement(eeh, None, pts, False, self.m)
            else:
                LineStringHandler.CreateLineStringElement(eeh, None, pts, False, self.m)
        elif t in ("arc", "circle"):
            c = T(*d["c"])
            r = d["r"] * self.k * (xf[3] if xf and len(xf) > 3 else 1.0)
            if t == "circle":
                a0, sw = 0.0, 2 * math.pi
            else:
                a0 = math.radians(d["a0"] + rot0)
                sw = math.radians((d["a1"] - d["a0"]) % 360)
            ArcHandler.CreateArcElement(eeh, None, c, r, r, 0.0, a0, sw, False, self.m)
        elif t == "text":
            return self.text(d, T, rot0, xf[3] if xf and len(xf) > 3 else 1.0)
        else:
            return None
        self.symb(eeh, d["lv"])
        return eeh

    def text(self, d, T, rot0=0.0, ks=1.0):
        h = d["h"] * self.k * ks
        rp = RunProperties.Create(self.font, DPoint2d(h * 0.85, h), self.m)
        tbp = TextBlockProperties.Create(self.m)
        pp = ParagraphProperties.Create(self.m)
        j = {"MIDDLE_CENTER": TextElementJustification.eCenterMiddle, "MIDDLE_LEFT": TextElementJustification.eLeftMiddle,
             "LEFT": TextElementJustification.eLeftBaseline, "MIDDLE_RIGHT": TextElementJustification.eRightMiddle}.get(d.get("j"), TextElementJustification.eLeftBaseline)
        pp.SetJustification(j)
        tb = TextBlock(tbp, pp, rp, self.m)
        tb.AppendText(d["s"])
        rot = math.radians(d.get("rot", 0) + rot0)
        if rot:
            tb.SetOrientation(RotMatrix.FromAxisAndRotationAngle(2, rot))
        tb.SetUserOrigin(T(*d["p"]))
        tb.PerformLayout()
        eeh = EditElementHandle()
        r = TextHandlerBase.CreateElement(eeh, None, tb)
        if r != TextBlockToElementResult.eTEXTBLOCK_TO_ELEMENT_RESULT_Success:
            log("text fail %s %s" % (d["s"], r))
            return None
        self.symb(eeh, d["lv"])
        return eeh

    def cell(self, d):
        ox, oy = d["p"]
        rot = d.get("rot", 0.0)
        ks = d.get("scale", 1.0)
        eeh = EditElementHandle()
        rm = RotMatrix.FromAxisAndRotationAngle(2, math.radians(rot))
        NormalCellHeaderHandler.CreateCellElement(eeh, d["name"], self.P(ox, oy), rm, False, self.m)
        for c in self.cells[d["name"]]:
            c = dict(c, lv=d["lv"])
            ch = self.prim(c, (ox, oy, rot, ks))
            if ch is not None:
                NormalCellHeaderHandler.AddChildElement(eeh, ch)
        NormalCellHeaderHandler.AddChildComplete(eeh)
        self.symb(eeh, d["lv"])
        return eeh


def item_type(dgnfile):
    lib = ItemTypeLibrary.FindByName("NYSDOT_PayItems", dgnfile)
    if lib is None:
        lib = ItemTypeLibrary("NYSDOT_PayItems", dgnfile, False)
        it = lib.AddItemType("PayItem", False)
        for pname, ptype in (("PayItem", CustomProperty.Type1.eString), ("Description", CustomProperty.Type1.eString),
                             ("Unit", CustomProperty.Type1.eString), ("Quantity", CustomProperty.Type1.eDouble)):
            p = it.AddProperty(pname, False)
            try:
                p.SetType(ptype)
            except Exception as e:
                log("prop type %s: %s" % (pname, e))
        r = lib.Write()
        log("item lib write: %s" % r)
        lib = ItemTypeLibrary.FindByName("NYSDOT_PayItems", dgnfile)
    return lib.GetItemTypeByName("PayItem")


def tag(eeh, it, item, dbg=False):
    """Attach the pay-item Item Type to an element already in the model."""
    if dbg: log("  tag: host")
    host = CustomItemHost(eeh, False)
    if dbg: log("  tag: apply")
    inst = host.ApplyCustomItem(it)
    if inst is None:
        if dbg: log("  tag: none")
        return False
    for k, v in item.items():
        val = ECValue(float(v)) if k == "Quantity" else ECValue(str(v))
        inst.SetValue(k, val)
    if dbg: log("  tag: write")
    r = inst.WriteChanges()
    if dbg: log("  tag: done %s" % r)
    return True


def attach(model, path):
    mon = DgnDocumentMoniker.CreateFromFileName(path, None) if hasattr(DgnDocumentMoniker, "CreateFromFileName") else None
    if mon is None:
        st, doc = DgnDocument.CreateFromFileName(path, None, -101, DgnDocument.FetchMode.eRead)
        mon = doc.GetMoniker()
    st, att = model.CreateDgnAttachment(mon, None, True)
    if att is None:
        log("attach fail %s %s" % (path, st))
        return
    att.SetNestDepth(1) if hasattr(att, "SetNestDepth") else None
    r = att.WriteToModel()
    log("attached %s: %s" % (path, r))


def main():
    open(LOG, "w").close()
    job = json.load(open(r"C:\Users\Public\MSTN\job.json"))
    data = json.load(open(job["json"]))
    mr = ISessionMgr.ActiveDgnModelRef
    model = mr.GetDgnModel()
    dgnfile = model.GetDgnFile()
    try:
        mi = model.GetModelInfo(); mi.SetName(job["model"]); model.SetModelInfo(mi)
    except Exception as e:
        log("rename: %s" % e)
    uor = setup_units(model, job.get("plot_scale", 240.0))
    lv = make_levels(dgnfile, data["levels"])
    b = Builder(model, uor, lv, data)
    b.styles = make_linestyles(dgnfile, job.get("plot_scale", 240.0) / 12.0)
    try:
        it = item_type(dgnfile)
    except Exception:
        log("itemtype: " + traceback.format_exc()); it = None
    n = nt = bad = 0
    pending = []
    for i, d in enumerate(data["elements"]):
        if job.get("trace"): log("el %d %s %s" % (i, d["t"], d.get("name", d.get("s", ""))))
        try:
            eeh = b.cell(d) if d["t"] == "cell" else b.prim(d)
            if eeh is None:
                bad += 1; continue
            eeh.AddToModel()
            n += 1
            if "item" in d:
                pending.append([eeh.GetElementId(), d["item"]])
        except Exception:
            bad += 1
            if bad < 4: log("elem %s: %s" % (d.get("t"), traceback.format_exc()))
    log("elements added %d, to tag %d, failed %d" % (n, len(pending), bad))
    json.dump(pending, open(r"C:\Users\Public\MSTN\pending_tags.json", "w"))
    for ref in job.get("refs", []):
        try:
            attach(model, ref)
        except Exception:
            log("attach: " + traceback.format_exc())
    dgnfile.ProcessChanges(DgnSaveReason.eUserInitiated)
    log("saved")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
    log("END")
