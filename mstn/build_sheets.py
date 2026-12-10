"""Create the 9 sheet models (34 x 22 in.) in the active file, draw border, title block, tables and
details, and attach the design models as references at plan scale with clip boundaries."""
import json, math, sys, traceback
sys.path.insert(0, r"C:\Users\Public\MSTN")
LOG = r"C:\Users\Public\MSTN\sheets.log"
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
import build_design as B
B.log = log

INCH = 0.0254


def sheet_model(dgnfile, name, seed):
    st = MsPyDgnModelStatus() if "MsPyDgnModelStatus" in globals() else None
    m = dgnfile.CreateNewModel(st, name, DgnModelType.eSheet, False, seed)
    if m is None:
        log("create model failed %s %s" % (name, st))
        return None
    mi = m.GetModelInfo()
    u = UnitDefinition.GetStandardUnit(StandardUnit.eEnglishInches)
    mi.SetWorkingUnits(u, u)
    try:
        # the sheet definition is edited in place; its size and origin are in storage units (UORs),
        # the units only set how the sheet size is shown. 34 x 22 in. = ANSI D, printed at 1:1.
        k = mi.GetUorPerMeter() * INCH
        sd = mi.GetSheetDef()
        sd.Enable(True)
        sd.SetUnits(u)
        sd.SetSize(34.0 * k, 22.0 * k)
        sd.SetOrigin(DPoint2d(0, 0))
        sd.SetFormName("ANSI D")
        sd.SetPltFileName("pdf.pltcfg")
        sd.SetPlotScaleFactor(1.0)
        sd.SetSheetNumber(int(name[:2]))
        sd.SetSheetName(name[3:])
    except Exception as e:
        log("sheetdef %s: %s" % (name, e))
    m.SetModelInfo(mi)
    m.SaveModelSettings()
    return m


def attach(model, r, uor_in):
    st, doc = DgnDocument.CreateFromFileName(r["file"], None, -101, DgnDocument.FetchMode.eRead)
    mon = doc.GetMoniker()
    st, att = model.CreateDgnAttachment(mon, r["model"], True)
    if att is None:
        log("attach fail %s %s" % (r["file"], st)); return
    ref_uor_ft = 10000.0 * (1200.0 / 3937.0)
    att.SetStoredScale(1.0 / r["scale"])
    att.SetMasterOrigin(DPoint3d(r["at"][0] * uor_in, r["at"][1] * uor_in, 0))
    att.SetRefOrigin(DPoint3d(r["ref"][0] * ref_uor_ft, r["ref"][1] * ref_uor_ft, 0))
    try:
        att.SetNestDepth(2)
    except Exception:
        pass
    # clip: rectangle in sheet UORs, measured from the attachment's master origin
    hw, hh = r["clip"][0] / 2 * uor_in, r["clip"][1] / 2 * uor_in
    pts = [DPoint2d(-hw, -hh), DPoint2d(hw, -hh), DPoint2d(hw, hh), DPoint2d(-hw, hh), DPoint2d(-hw, -hh)]
    try:
        log("clip %s" % att.SetClipPoints(pts))
    except Exception as e:
        log("clip err %s" % e)
    rr = att.WriteToModel()
    log("attached %s scale 1:%s -> %s display %s" % (r["model"], r["scale"], rr, att.GetDisplayScale() if hasattr(att, "GetDisplayScale") else "?"))


def main():
    open(LOG, "w").close()
    data = json.load(open(r"C:\Users\Public\MSTN\sheets.json"))
    active = ISessionMgr.ActiveDgnModelRef.GetDgnModel()
    dgnfile = active.GetDgnFile()
    lv = B.make_levels(dgnfile, data["levels"])
    styles = B.make_linestyles(dgnfile, 1.0)
    for sh in data["sheets"]:
        try:
            m = sheet_model(dgnfile, sh["name"], None)
            if m is None:
                continue
            uor_in = m.GetModelInfo().GetUorPerMeter() * INCH
            b = B.Builder(m, uor_in, lv, {"cells": data["cells"], "levels": data["levels"]})
            b.styles = styles
            n = bad = 0
            for d in sh["elements"]:
                try:
                    eeh = b.cell(d) if d["t"] == "cell" else b.prim(d)
                    if eeh is None:
                        bad += 1; continue
                    eeh.AddToModel(); n += 1
                except Exception:
                    bad += 1
                    if bad < 3: log(traceback.format_exc())
            for r in sh["refs"]:
                try:
                    attach(m, r, uor_in)
                except Exception:
                    log("attach: " + traceback.format_exc())
            log("%s: %d elements, %d failed, uor/in %.3f" % (sh["name"], n, bad, uor_in))
        except Exception:
            log(traceback.format_exc())
    dgnfile.ProcessChanges(DgnSaveReason.eUserInitiated)
    log("saved")


try:
    main()
except Exception:
    log(traceback.format_exc())
log("END")
