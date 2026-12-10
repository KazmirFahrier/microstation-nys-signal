"""Second pass: attach the NYSDOT pay-item Item Type to the elements listed by build_design.py."""
import json, traceback
LOG = r"C:\Users\Public\MSTN\tag.log"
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
open(LOG, "w").close()
try:
    job = json.load(open(r"C:\Users\Public\MSTN\tagjob.json"))
    pend = json.load(open(r"C:\Users\Public\MSTN\pending_tags.json"))
    model = ISessionMgr.ActiveDgnModelRef.GetDgnModel()
    dgnfile = model.GetDgnFile()
    lib = ItemTypeLibrary.FindByName("NYSDOT_PayItems", dgnfile)
    it = lib.GetItemTypeByName("PayItem")
    lo, hi = job.get("range", [0, len(pend)])
    n = 0
    for eid, item in pend[lo:hi]:
        log("tag %s" % eid)
        eeh = EditElementHandle(eid, model)
        host = CustomItemHost(eeh, False)
        inst = host.ApplyCustomItem(it)
        if inst is None:
            log(" none"); continue
        for k, v in item.items():
            inst.SetValue(k, ECValue(float(v)) if k == "Quantity" else ECValue(str(v)))
        inst.WriteChanges()
        n += 1
    log("tagged %d" % n)
    dgnfile.ProcessChanges(DgnSaveReason.eUserInitiated)
except Exception:
    log(traceback.format_exc())
log("END")
