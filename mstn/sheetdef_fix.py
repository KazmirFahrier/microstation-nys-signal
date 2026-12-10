"""Inspect, and optionally set up, the sheet definition of every sheet model in the open sheets file.
Job file sdjob.json: {"mode": "probe" | "setup", "log": "<log file name>"}.
probe logs units, size, origin, global origin, plot scale, form and printer driver of each sheet;
setup also sets the form (ANSI D), the PDF printer driver, plot scale 1.0, and the sheet number and name,
so Print Organizer and "print boundary sheet" pick up a 34 x 22 in. sheet."""
import json, time, traceback
JOB = json.load(open(r"C:\Users\Public\MSTN\sdjob.json"))
LOG = "C:\\Users\\Public\\MSTN\\" + JOB.get("log", "sd.log")


def log(m):
    for _i in range(100):
        try:
            with open(LOG, "a") as f:
                f.write(str(m) + "\n")
            return
        except OSError:
            time.sleep(0.1)


from MSPyBentley import *
from MSPyECObjects import *
from MSPyBentleyGeom import *
from MSPyDgnPlatform import *
from MSPyDgnView import *
from MSPyMstnPlatform import *


def ws(getter):
    w = WString()
    try:
        getter(w)
        return str(w)
    except Exception as e:
        return "err " + str(e).splitlines()[0]


def describe(name, mi, sd):
    u = UnitDefinition()
    sd.GetUnits(u)
    o = DPoint2d()
    sd.GetOrigin(o)
    go = DPoint3d()
    try:
        mi.GetGlobalOrigin(go)
    except Exception:
        try:
            go = mi.GetGlobalOrigin()
        except Exception as e:
            go = "err %s" % str(e).splitlines()[0]
    log("%s: units %s/%s size %s origin %.3f,%.3f GO %s uor/m %.1f scale %s form [%s] plt [%s] style [%s] num %s name [%s] enabled %s" % (
        name, u.GetNumerator(), u.GetDenominator(), sd.GetSize(), o.x, o.y, go, mi.GetUorPerMeter(),
        sd.GetPlotScaleFactor(), ws(sd.GetFormName), ws(sd.GetPltFileName), ws(sd.GetPrintStyleName),
        sd.GetSheetNumber(), ws(sd.GetSheetName), sd.IsEnabled()))


try:
    mode = JOB["mode"]
    f = ISessionMgr.GetActiveDgnFile()
    for idx in f.GetModelIndex():
        m = f.FindLoadedModelById(idx.GetModelId())
        if m is None:
            r = f.LoadRootModelById(idx.GetModelId(), True)
            m = r[-1] if isinstance(r, tuple) else r
        mi = m.GetModelInfo()
        if mi.GetModelType() != DgnModelType.eSheet:
            continue
        sd = mi.GetSheetDef()
        name = idx.GetName()
        describe(name, mi, sd)
        if mode == "setup":
            try:
                if JOB.get("uor"):
                    k = mi.GetUorPerMeter() * 0.0254
                    sd.SetSize(34.0 * k, 22.0 * k)
                sd.SetFormName("ANSI D")
                sd.SetPltFileName("pdf.pltcfg")
                sd.SetPlotScaleFactor(1.0)
                sd.SetSheetNumber(int(name[:2]))
                sd.SetSheetName(name[3:])
                m.SetModelInfo(mi)
                m.SaveModelSettings()
                describe("   -> " + name, m.GetModelInfo(), m.GetModelInfo().GetSheetDef())
            except Exception:
                log(traceback.format_exc())
    if mode == "setup":
        f.ProcessChanges(DgnSaveReason.eUserInitiated)
        log("saved")
except Exception:
    log(traceback.format_exc())
log("END")
