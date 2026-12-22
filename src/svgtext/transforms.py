from typing import Self
from svgtext.core import SVGElement
from math import isfinite

Point = tuple[float, float]
Bounds = tuple[float, float, float, float] 
Matrix = tuple[float, float, float, float, float, float] 

def _normalised(b: Bounds) -> Bounds:
    x0, y0, x1, y1 = b
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

class SVGTransformMatrix(SVGElement):
    def __init__(self, 
                 scale_x : float, 
                 skew_x : float, 
                 skew_y : float, 
                 scale_y : float, 
                 translate_x : float, 
                 translate_y : float,
                 content : SVGElement | None = None):

        self.scale_x=scale_x 
        self.skew_x=skew_x 
        self.skew_y=skew_y 
        self.scale_y=scale_y 
        self.translate_x=translate_x 
        self.translate_y=translate_y 
        matrix: Matrix = (scale_x, skew_y, skew_x, scale_y,
                                translate_x, translate_y)
        self._matrix = matrix
        self.element="g"
        self.attributes={"transform" : "matrix(" + ",".join(repr(float(v)) for v in self._matrix) + ")"}
        if content is None:
            self.content = "%%placeholder%%"
            self.bounds = (0.0, 0.0, 0.0, 0.0)
        else:
            self.content = content
            self.bounds = self._transform_bounds(content.bounds)


    def _apply(self, x, y):
        x1 = (self.scale_x * x) + (self.skew_y * y) + self.translate_x
        y1 = (self.skew_x * x) + (self.scale_y * y) + self.translate_y
        return x1, y1
    
    def _transform_bounds(self, bounds: Bounds) -> Bounds:
        x0, y0, x1, y1 = bounds
        xs, ys = zip(*(self._apply(x, y) for x in (x0, x1) for y in (y0, y1)))
        return min(xs), min(ys), max(xs), max(ys)

    @classmethod
    def move_to_location(cls, 
                    content : SVGElement,
                    location : Point) -> Self:
        """Translate content so the top-left of its bounds lands on location."""
        x, y = location
        bx0, by0, *_ = _normalised(content.bounds)
        return cls(1.0, 0.0, 0.0, 1.0, x - bx0, y - by0, content)
    
    @classmethod
    def resize_to_bounds(cls, content: SVGElement, 
                         target_bounds: Bounds,
                         preserve_aspect: bool = False) -> Self:
        sx0, sy0, sx1, sy1 = _normalised(content.bounds)
        tx0, ty0, tx1, ty1 = _normalised(target_bounds)
        w_s, h_s = sx1 - sx0, sy1 - sy0
        w_t, h_t = tx1 - tx0, ty1 - ty0

        if not all(map(isfinite, (w_s, h_s, w_t, h_t))):
            raise ValueError("bounds must be finite")
        if w_s == 0 or h_s == 0:
            raise ValueError(f"cannot scale degenerate bounds {content.bounds}")

        scale_x, scale_y = w_t / w_s, h_t / h_s
        off_x = off_y = 0.0
        if preserve_aspect:                       # 'meet', centred
            scale_x = scale_y = min(scale_x, scale_y)
            off_x = (w_t - scale_x * w_s) / 2
            off_y = (h_t - scale_y * h_s) / 2

        return cls(scale_x, 0.0, 0.0, scale_y,
                   tx0 + off_x - scale_x * sx0,
                   ty0 + off_y - scale_y * sy0,
                   content)
