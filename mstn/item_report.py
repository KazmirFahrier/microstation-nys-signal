"""Item Type quantity report for the active design model.

1. Stores a MicroStation report definition (Reports > NYSDOT > Pay Item Quantities) in the file,
   listing the PayItem Item Type properties of every tagged element, sorted by pay item.
2. Reads the same Item Type values element by element and writes them to items_<model>.csv,
   so the model quantities can be checked against calcs/out/quantities.csv.
"""
import csv, time, traceback
LOG = r"C:\Users\Public\MSTN\report.log"
LIB, IT = "NYSDOT_PayItems", "PayItem"
PROPS = ["PayItem", "Description", "Unit", "Quantity"]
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


def ecstr(v):
    for get in (lambda: v.GetString(), lambda: v.String):
        try:
            s = get()
            if s is not None:
                return str(s)
        except Exception:
            pass
    return ""


def ecdbl(v):
    for get in (lambda: v.GetDouble(), lambda: v.Double):
        try:
            return float(get())
        except Exception:
            pass
    return 0.0


def make_report(dgn_file, lib, it):
    schema = lib.GetInternalName()
    path = "NYSDOT\\Pay Item Quantities"
    try:
        if ReportDefinitionNode.FindByPath(path, dgn_file):
            log("report definition already in file")
            return
    except Exception:
        pass
    cat = ReportCategoryNode("NYSDOT", -1, dgn_file)
    rep = ReportDefinitionNode(cat.CreateReportDefinition("Pay Item Quantities", -1, False))
    rep.SetScope(ReportScope())
    hs = DgnECHostSpecification()
    classes = SchemaNameClassNamePairArray()
    classes.append(SchemaNameClassNamePair(schema, it.GetName()))
    hs.SetPrimaryClasses(classes)
    hsa = DgnECHostSpecificationArray()
    hsa.append(hs)
    rep.SetHostSpecifications(hsa)
    grp = ColumnGroupNode(rep.GetColumnGroupNode(True))
    for p in PROPS:
        col = ColumnDefinitionNode(grp.CreateColumnDefinition(p, -1))
        acc = ReportColumnAccessorArray()
        acc.append(ReportColumnAccessor(QualifiedECAccessor(schema, it.GetName(), p)))
        col.SetAccessors(acc)
        col.Write()
    srt = SortingGroupNode(rep.GetSortingGroupNode(True))
    srt.CreateSortingRule("PayItem", -1).Write()
    log("report write %s %s" % (rep.Write(), cat.Write()))


try:
    model = ISessionMgr.ActiveDgnModel
    dgn_file = model.GetDgnFile()
    name = model.GetModelName()
    lib = ItemTypeLibrary.FindByName(LIB, dgn_file)
    it = lib.GetItemTypeByName(IT)
    try:
        make_report(dgn_file, lib, it)
    except Exception:
        log("report definition failed:\n" + traceback.format_exc())
    rows = []
    for ref in model.GetGraphicElements():
        eid = ref.GetElementId()
        eeh = EditElementHandle(eid, model)
        inst = CustomItemHost(eeh, False).GetCustomItem(LIB, IT)
        if inst is None:
            continue
        vals = []
        for p in PROPS:
            v = ECValue()
            inst.GetValue(v, p)
            vals.append(ecdbl(v) if p == "Quantity" else ecstr(v))
        rows.append([name, eid] + vals)
    out = r"C:\Users\Public\MSTN\items_%s.csv" % name.replace(" ", "_")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Model", "ElementId"] + PROPS)
        w.writerows(rows)
    log("%s: %d tagged elements -> %s" % (name, len(rows), out))
    dgn_file.ProcessChanges(DgnSaveReason.eUserInitiated)
except Exception:
    log(traceback.format_exc())
log("END")
