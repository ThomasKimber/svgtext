import numpy as np
from math import ceil
from svgtext.core import SVGElement, kwarg_filter

def catmull_rom_to_bezier(points, tangents):
    """Convert Catmull-Rom segments to cubic Bezier control points."""
    n = len(points)
    segments = []
    for i in range(n):
        p0 = points[i]
        p3 = points[(i + 1) % n]
        p1 = p0 + tangents[i] / 6.0
        p2 = p3 - tangents[(i + 1) % n] / 6.0
        segments.append((p0, p1, p2, p3))
    return segments

def to_svg_path(segments):
    p0 = segments[0][0]
    d = f"M {p0[0]:.4f} {p0[1]:.4f}"
    for _, c1, c2, p3 in segments:
        d += f" C {c1[0]:.4f} {c1[1]:.4f}, {c2[0]:.4f} {c2[1]:.4f}, {p3[0]:.4f} {p3[1]:.4f}"
    return d + " Z"

def superformula_generalized(m1 : float=1, 
                             m2 : float=1, 
                             n1 : float=4.5, 
                             n2 : float=10, 
                             n3 : float=10, 
                             a : float=1, 
                             b : float=1):

    """
m₁, m₂: Frequencies of the cosine and sine terms; when equal they set the rotational symmetry (integer m gives m-fold symmetry). 
Separate values allow asymmetric shapes where r(0) ≠ r(2π).
n₁: Overall pinch — smaller values produce star-like bursts, larger values flatten sides toward polygons. 
n₂, n₃: Control the shape of each lobe's profile; values > 2 bulge outward, values < 2 dimple inward. 
a, b: Scale factors along the respective axes; a = b preserves isotropy, differing values stretch the curve elliptically. 

"""
    phi_count=ceil(max(min(m1*m2, 1000),27))
    phi = np.linspace(0, 2 * np.pi, phi_count, endpoint=False)
    r = ((abs(np.cos(m1 * phi / 4) / a)**n2) +
         (abs(np.sin(m2 * phi / 4) / b)**n3)) ** (-1 / n1)
    x, y =  r * np.cos(phi), r * np.sin(phi)
    return np.column_stack([x, y])


class SVGGielis(SVGElement):
    def __init__(self, 
                 x : float, 
                 y : float, 
                 m1 : float, 
                 m2 : float, 
                 n1 : float, 
                 n2 : float, 
                 n3 : float, 
                 a : float, 
                 b : float,
                 **kwargs):
        self.element="path"
        pts = superformula_generalized(m1, m2, n1, n2, n3, a, b)
        tangents = np.roll(pts, -1, axis=0) - np.roll(pts, 1, axis=0)
        bezier=catmull_rom_to_bezier(pts, tangents)
        b_points = [p*2 for b in bezier for p in b]
        path = to_svg_path(bezier)
        bx,by =  np.array(list(zip(*pts)))
        self.bounds = (bx.min(), by.min(), bx.max(), by.max())

        self.attributes={**{
            "d":path
        }, **kwarg_filter(kwargs, {"style_class", "stroke", "stroke_width", "fill", "fill_opacity"})}
        if kwargs.get("title") is None:
            self.content=""
        else:
            self.content=f"<title>{kwargs.get("title")}</title>"
        