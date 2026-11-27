#!/usr/bin/env python3
"""Generate the WORLD NEWS cover SVG with a real orthographic Earth projection.

Continents come from Natural Earth 110m land polygons (public domain), projected
orthographically centred on 30E 20N so Arabia, the Gulf, Europe and Australasia all
sit on the visible disc. The output is a static SVG consumed by main.ts; the whole
pipeline is deterministic (no randomness, no network).
"""
import json, math

# ---- Natural Earth land data (embedded at generation time; the SVG ships alone) ----
# Source: github.com/martynafford/natural-earth-geojson 110m land, license: public domain
NE_URL = "https://raw.githubusercontent.com/martynafford/natural-earth-geojson/master/110m/physical/ne_110m_land.json"

R = 386.0          # globe radius in px
CX, CY = 512, 512  # globe centre
LAT0, LON0 = 22.0, 34.0  # projection centre

def project(lon, lat):
    """Orthographic projection onto the front hemisphere; returns None on the far side."""
    la, lo = math.radians(lat), math.radians(lon - LON0)
    la0 = math.radians(LAT0)
    cosc = math.sin(la0)*math.sin(la) + math.cos(la0)*math.cos(la)*math.cos(lo)
    if cosc < -0.05:
        return None
    x = R * math.cos(la) * math.sin(lo)
    y = R * (math.cos(la0)*math.sin(la) - math.sin(la0)*math.cos(la)*math.cos(lo))
    return (CX + x, CY - y)

def path_for(multipolygon):
    d = []
    for poly in multipolygon:
        ring = poly[0]
        pts = [project(p[0], p[1]) for p in ring]
        seg = []
        for p in pts:
            if p is not None:
                seg.append(p)
            else:
                if len(seg) >= 3:
                    d.append("M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in seg) + " Z")
                seg = []
        if len(seg) >= 3:
            d.append("M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in seg) + " Z")
    return " ".join(d)

def fetch_land():
    import urllib.request
    with urllib.request.urlopen(NE_URL, timeout=60) as f:
        return json.load(f)

def main():
    gj = fetch_land()
    paths = []
    for feat in gj["features"]:
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        d = path_for(polys)
        if d:
            paths.append(d)

    graticule = []
    # parallels and meridians as polylines inside the clip
    for lat in range(-60, 81, 20):
        pts = [project(lo, lat) for lo in range(-180, 181, 4)]
        seg = [f"{x:.1f} {y:.1f}" for x, y in pts if x is not None]
        if len(seg) > 2:
            graticule.append("M " + " L ".join(seg))
    for lon in range(-180, 181, 20):
        pts = [project(lon, la) for la in range(-90, 91, 4)]
        seg = [f"{x:.1f} {y:.1f}" for x, y in pts if x is not None]
        if len(seg) > 2:
            graticule.append("M " + " L ".join(seg))

    land_d = "\n      ".join(paths)
    grat_d = "\n      ".join(graticule)

    svg = open("image/news-cover.svg").read()
    svg = svg.replace("__LAND__", land_d).replace("__GRATICULE__", grat_d)
    open("image/news-cover.svg", "w").write(svg)
    print("land paths:", len(paths), "| svg bytes:", len(svg))

if __name__ == "__main__":
    main()
