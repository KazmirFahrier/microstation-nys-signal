# Photometric files

Manufacturer IES LM-63 files used by `calcs/photometry.py` for the point-by-point illuminance check.
Downloaded from the Leotek resource library (leotek.com, "IES Files GCM J Series" and "IES Files GCL J
Series", 4000K sets) on 2026-12-10 and copied here unchanged under short names.

| File | Leotek catalog number | Use | Source data |
|---|---|---|---|
| `type3.ies` | GCM2-60J-MV-40K-3R-XX-155 | L1 to L4, Type III, 100 W | Scaled by Leotek from its NVLAP LM-79 test of GCM3-60J-MV-40K-3R-XX-190 |
| `type2.ies` | GCM1-60J-MV-40K-2R-XX-095 | L5 to L8, Type II, 59 W | LM-79 test by UL Verification Services, 12/4/2019 |
| `first_type3.ies` | GCL1-80J-MV-40K-3R-XX-255 | Comparison only: the first layout's 170 W class corner luminaire | LM-79 test by UL Verification Services |

The plans specify the luminaires by NYSDOT pay item (670.01101302 and 670.01100302); these files
are the photometry basis, "or approved equal". The photometric data belongs to Leotek.
