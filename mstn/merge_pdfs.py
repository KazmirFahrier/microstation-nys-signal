"""Build the plan set PDF: take the 9-page Print Organizer output (or, without it, merge the 9 sheets
printed one by one), add bookmarks and document properties, and optionally render small previews.

usage: merge_pdfs.py [--po <Print Organizer pdf>] [preview dir]"""
import sys, json, pathlib
import pymupdf as fitz
root = pathlib.Path(__file__).resolve().parent.parent
args = sys.argv[1:]
po = None
if args[:1] == ["--po"]:
    po, args = pathlib.Path(args[1]), args[2:]
names = [s["name"] for s in json.loads((root / "mstn" / "json" / "sheets.json").read_text())["sheets"]]
if po:
    out = fitz.open(po)
    assert out.page_count == len(names), f"{po} has {out.page_count} pages, expected {len(names)}"
    source = "MicroStation 2026 Print Organizer (dgn/NY990_CR47_Plan_Set.pset)"
else:
    src = sorted((root / "pdf" / "sheets").glob("[0-9][0-9]_*.pdf"))
    out = fitz.open()
    for f in src:
        out.insert_pdf(fitz.open(f))
    source = "MicroStation 2026, sheet by sheet"
out.set_toc([[1, n, i + 1] for i, n in enumerate(names)])
out.set_metadata({"title": "NY 990 at CR 47 - Signal Replacement and Intersection Lighting (portfolio plan set)",
                  "author": "K. Fahrier", "subject": "Portfolio project - not for construction",
                  "creator": source})
target = root / "pdf" / "NY990_CR47_Plan_Set.pdf"
out.save(target, garbage=3, deflate=True)
print(target, out.page_count, "pages", target.stat().st_size, "bytes", "from", source)
prev = pathlib.Path(args[0]) if args else None
if prev:
    prev.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(out):
        p.get_pixmap(dpi=45).save(prev / f"p{i+1:02d}.png")
        print(i + 1, p.rect.width / 72, "x", p.rect.height / 72, "in.", len(p.get_drawings()), "paths", len(p.get_text()), "chars")
