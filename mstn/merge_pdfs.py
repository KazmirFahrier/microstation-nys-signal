"""Merge the 9 printed sheets into one plan set PDF and render small previews for checking."""
import sys, pathlib
import pymupdf as fitz
root = pathlib.Path(__file__).resolve().parent.parent
src = sorted((root / "pdf" / "sheets").glob("[0-9][0-9]_*.pdf"))
out = fitz.open()
for f in src:
    d = fitz.open(f)
    out.insert_pdf(d)
toc = [[1, f.stem.replace("_", " "), i + 1] for i, f in enumerate(src)]
out.set_toc(toc)
out.set_metadata({"title": "NY 990 at CR 47 - Signal Replacement and Intersection Lighting (portfolio plan set)",
                  "author": "K. Fahrier", "subject": "Portfolio project - not for construction",
                  "creator": "MicroStation 2026 (Bentley Education)"})
target = root / "pdf" / "NY990_CR47_Plan_Set.pdf"
out.save(target, garbage=3, deflate=True)
print(target, out.page_count, "pages", target.stat().st_size, "bytes")
prev = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
if prev:
    prev.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(out):
        p.get_pixmap(dpi=45).save(prev / f"p{i+1:02d}.png")
        print(i + 1, p.rect.width / 72, "x", p.rect.height / 72, "in.", len(p.get_drawings()), "paths", len(p.get_text()), "chars")
