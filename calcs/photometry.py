"""Point-by-point horizontal illuminance on the intersection pavement (IES RP-8-22 intersection method).

Reads the manufacturer's photometric files (IES LM-63, type C) from data/photometry/, places each luminaire at
the end of its davit arm, with the street side (C = 0 deg; the files are bilaterally symmetric
about the 0-180 plane, C = 90 along the road) pointing out along the arm, and sums the direct
illuminance E = I(C, gamma) cos(gamma) / d^2 at each grid point (inverse-square and cosine laws), times the
light loss factor. Calculation zone: the pavement inside the outer crosswalk lines (curb to curb on both roads
plus the corner returns). Design grid: 5 ft, evenly spaced with half a space at the edges. Check grid: 1 ft, so
the minimum is not missed between design points.

The first layout (sized by the lumen method: 170 W, 24,000 lm corner luminaires with the arms aimed at the
intersection center) is kept as a comparison case, with its photometric file (first_type3.ies).

Usage: python photometry.py  (writes out/photometry_grid.csv; design.py puts the results in calculations.md)."""
import bisect, csv, functools, math, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design as D  # noqa: E402

PHOTO_DIR = HERE.parent / "data" / "photometry"
IES_FILE = {"Type III": "type3.ies", "Type II": "type2.ies"}   # copies of the manufacturer's files, see README.md there
FIRST_TYPE3 = "first_type3.ies"   # first layout's corner luminaire (comparison only)
GRID_FT = 5.0    # design grid
CHECK_FT = 1.0   # check grid


class IES:
    """LM-63 photometric file, type C photometry (roadway luminaires)."""

    def __init__(self, path):
        text = pathlib.Path(path).read_text(errors="replace").splitlines()
        self.header = [l for l in text if l.startswith("[")]
        i = next(k for k, l in enumerate(text) if l.strip().upper().startswith("TILT"))
        if text[i].split("=", 1)[1].strip().upper() != "NONE":
            raise ValueError("TILT data in the file is not supported")
        nums = " ".join(text[i + 1:]).replace(",", " ").split()
        v = [float(x) for x in nums]
        n_lamps, lm_lamp, mult, n_v, n_h, ptype, units, w, l_, h = v[:10]
        if int(ptype) != 1:
            raise ValueError("only type C photometry is supported")
        ballast, _future, self.watts = v[10:13]
        k = 13
        n_v, n_h = int(n_v), int(n_h)
        self.v = v[k:k + n_v]; k += n_v
        self.h = v[k:k + n_h]; k += n_h
        cd = v[k:k + n_v * n_h]
        if len(cd) != n_v * n_h:
            raise ValueError("candela table is short")
        scale = mult * ballast
        self.cd = [[c * scale for c in cd[j * n_v:(j + 1) * n_v]] for j in range(n_h)]
        self.lumens_lamp = lm_lamp
        # Absolute photometry (LED) gives -1 lamp lumens; compute the flux from the candela table.
        self.lumens = self._flux()

    def _flux(self):
        """Zonal lumens: integrate I over the sphere using the vertical and horizontal grid."""
        hs = self._full_h()
        tot = 0.0
        for a in range(len(self.v) - 1):
            g0, g1 = math.radians(self.v[a]), math.radians(self.v[a + 1])
            band = math.cos(g0) - math.cos(g1)
            for b in range(len(hs) - 1):
                dc = math.radians(hs[b + 1] - hs[b])
                i = (self.intensity(hs[b], self.v[a]) + self.intensity(hs[b], self.v[a + 1])
                     + self.intensity(hs[b + 1], self.v[a]) + self.intensity(hs[b + 1], self.v[a + 1])) / 4
                tot += i * band * dc
        return tot

    def _full_h(self):
        return [x * 5.0 for x in range(73)]

    def _h_index(self, c):
        """Map a horizontal angle onto the file's angles using its symmetry."""
        last = self.h[-1]
        c %= 360.0
        if len(self.h) == 1:
            return 0.0
        if last == 90.0:       # quadrant symmetry
            c = c if c <= 90 else 180 - c if c <= 180 else c - 180 if c <= 270 else 360 - c
        elif last == 180.0:    # bilateral symmetry about the 0-180 plane
            c = c if c <= 180 else 360 - c
        return c

    def intensity(self, c, g):
        c = self._h_index(c)
        if g > self.v[-1] or g < self.v[0]:
            return 0.0
        rows = self.cd

        def vert(row):
            j = bisect.bisect_right(self.v, g) - 1
            j = min(max(j, 0), len(self.v) - 2)
            t = (g - self.v[j]) / (self.v[j + 1] - self.v[j])
            return row[j] * (1 - t) + row[j + 1] * t

        if len(self.h) == 1:
            return vert(rows[0])
        k = bisect.bisect_right(self.h, c) - 1
        k = min(max(k, 0), len(self.h) - 2)
        t = (c - self.h[k]) / (self.h[k + 1] - self.h[k])
        return vert(rows[k]) * (1 - t) + vert(rows[k + 1]) * t


def luminaire_heads(corner_aim="radial"):
    """(name, x, y, mount ft, aim deg CCW from +x, distribution) for every luminaire, at the end of its arm.
    corner_aim "center" swings the corner arms to point at the intersection center (the first layout)."""
    out = []
    for l in D.LUMINAIRES:
        ex, ey = D.arm_end(l)
        if corner_aim == "center" and abs(l.x) < 100:
            k = D.ARM_FT / math.hypot(l.x, l.y)
            ex, ey = l.x - l.x * k, l.y - l.y * k
        out.append((l.name.split()[0], ex, ey, l.mount_ft, math.degrees(math.atan2(ey - l.y, ex - l.x)), l.dist))
    return out


def on_pavement(x, y):
    """Inside the outer crosswalk lines and on the roadway (both roads curb to curb plus the corner returns)."""
    if abs(x) > D.XW_SR[1] or abs(y) > D.XW_CR[1]:
        return False
    if abs(x) <= D.CR_HALF or abs(y) <= D.SR_HALF:
        return True
    cx, cy = D.CR_HALF + D.CORNER_R, D.SR_HALF + D.CORNER_R
    return abs(x) < cx and abs(y) < cy and math.hypot(abs(x) - cx, abs(y) - cy) > D.CORNER_R


def pavement_area():
    """Area of the calculation zone (sq ft): both roads curb to curb out to the outer crosswalk lines, plus the
    four corner-return fillets."""
    sr = 2 * D.XW_SR[1] * 2 * D.SR_HALF
    cr = 2 * D.CR_HALF * 2 * D.XW_CR[1]
    return sr + cr - 2 * D.CR_HALF * 2 * D.SR_HALF + 4 * D.CORNER_R ** 2 * (1 - math.pi / 4)


def grid(spacing=GRID_FT):
    """Points evenly spaced over the zone's extents with half a space at the edges (n = extent / spacing rounded
    up), kept where they fall on the pavement; symmetric about both centerlines."""
    def axis(lim):
        n = math.ceil(2 * lim / spacing - 1e-9)
        step = 2 * lim / n
        return [-lim + step * (k + 0.5) for k in range(n)]
    return [(x, y) for x in axis(D.XW_SR[1]) for y in axis(D.XW_CR[1]) if on_pavement(x, y)]


def illuminance_fc(x, y, heads, phot):
    e = 0.0
    for name, lx, ly, h, aim, dist in heads:
        dx, dy = x - lx, y - ly
        r = math.hypot(dx, dy)
        gamma = math.degrees(math.atan2(r, h))
        # C = 0 points out along the arm (street side), C = 90 and 270 along the road, C = 180 house side
        c = (math.degrees(math.atan2(dy, dx)) - aim) % 360.0
        d2 = r * r + h * h
        e += phot[dist].intensity(c, gamma) * (h / math.sqrt(d2)) / d2
    return e * D.LLF


def _stats(pts, heads, phot):
    vals = [illuminance_fc(x, y, heads, phot) for x, y in pts]
    e_avg, e_min, e_max = sum(vals) / len(vals), min(vals), max(vals)
    return dict(points=len(pts), avg=e_avg, min=e_min, max=e_max, avg_min=e_avg / e_min, max_min=e_max / e_min,
                at_min=pts[vals.index(e_min)], values=vals, pts=pts)


def _files():
    missing = [f for f in list(IES_FILE.values()) + [FIRST_TYPE3] if not (PHOTO_DIR / f).exists()]
    if missing:
        sys.exit(f"photometric files missing in {PHOTO_DIR}: {', '.join(missing)}")
    return {k: IES(PHOTO_DIR / f) for k, f in IES_FILE.items()}


@functools.lru_cache(maxsize=None)
def compute(write=True):
    """Design result: 5 ft design grid, 1 ft check grid, and the same two grids for the comparison cases."""
    phot = _files()
    first = dict(phot, **{"Type III": IES(PHOTO_DIR / FIRST_TYPE3)})
    design, check = grid(GRID_FT), grid(CHECK_FT)
    r = _stats(design, luminaire_heads(), phot)
    fine = _stats(check, luminaire_heads(), phot)
    cases = {}
    for name, heads, ph in (("first layout", luminaire_heads("center"), first),
                            ("first luminaires, radial arms", luminaire_heads(), first),
                            ("final luminaires, arms at the center", luminaire_heads("center"), phot)):
        a, b = _stats(design, heads, ph), _stats(check, heads, ph)
        cases[name] = {"avg": a["avg"], "avg_min": a["avg_min"], "avg_min_check": b["avg_min"],
                      "at_min_check": b["at_min"]}
    cases["first layout"]["lumens"] = round(first["Type III"].lumens, -2)
    cases["first layout"]["watts"] = first["Type III"].watts
    if write:
        (HERE / "out").mkdir(exist_ok=True)
        with open(HERE / "out" / "photometry_grid.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["x_ft", "y_ft", "E_fc", "E_lux"])
            for (x, y), e in zip(r["pts"], r["values"]):
                w.writerow([f"{x:.2f}", f"{y:.2f}", f"{e:.3f}", f"{e * 10.764:.2f}"])
    r.update(grid_ft=GRID_FT, check_ft=CHECK_FT, area=pavement_area(), check=fine, cases=cases,
             lumens={k: p.lumens for k, p in phot.items()}, watts={k: p.watts for k, p in phot.items()})
    return r


def main():
    r = compute()
    print({k: v for k, v in r.items() if k not in ("values", "pts", "check")})
    print("check grid:", {k: v for k, v in r["check"].items() if k not in ("values", "pts")})
    return r


if __name__ == "__main__":
    main()
