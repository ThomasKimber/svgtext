from math import sin, cos, pi, sqrt
from svgtext.core import SVGElement, kwarg_filter

class SVGLine(SVGElement):
    def __init__(self, 
                 x1 : float, 
                 y1 : float, 
                 x2 : float, 
                 y2 : float, 
                 **kwargs):
        self.element="line"
        
        self.attributes={**{
            "x1":x1, 
            "y1":y1,
            "x2":x2, 
            "y2":y2}, **kwarg_filter(kwargs, {"style_class", "stroke", "stroke_width"})}
        self.bounds=(min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2))
        self.content=""

class SVGCircle(SVGElement):
    def __init__(self, 
                 r : int, 
                 cx : int, 
                 cy : int,
                 **kwargs):
        self.element="circle"
        self.bounds=(cx, cy, cx+(2*r), cy+(2*r)) # Convert to bb location
        self.attributes={**{
            "r":r, 
            "cx":cx+r,
            "cy":cy+r}, **kwarg_filter(kwargs, {"style_class", "fill", "stroke", "stroke_width", "fill_opacity"})}

        if kwargs.get("title") is None:
            self.content=""
        else:
            self.content=f"<title>{kwargs.get("title")}</title>"

class SVGCircleWithSpokes(SVGElement):
    def __init__(self, 
                    r : int, 
                    cx : int, 
                    cy : int,
                    spokes : int,
                    spoke_radius : int|None=None, 
                    rot_degrees : int|None=None,
                    **kwargs):
        self.element="g"
        if spoke_radius is None:
            spoke_radius=r
        spoke_radius = min(r,spoke_radius)
        if rot_degrees is None:
            rot_degrees=0
                    
        circle = SVGCircle(r, cx, cy, **kwargs)
        bounds=circle.bounds
        spoke_lines = []
        for spoke in range(0, spokes):
            θ=(2*pi*spoke/spokes)-(pi/2)+(rot_degrees/180*pi)
            spoke_svg=SVGLine(  cx+r, 
                                cy+r, 
                                (cx+r) + (spoke_radius * cos(θ)),
                                (cy+r) + (spoke_radius * sin(θ)), 
                                **kwargs)
            spoke_lines.append(spoke_svg)
            tlx,tly,brx,bry=spoke_svg.bounds
            bounds = (min(bounds[0], tlx),
                        min(bounds[1], tly),
                        max(bounds[2], brx),
                        max(bounds[3], bry))
        self.attributes={}

        self.bounds=bounds
        self.content=str(circle)+"".join([str(s) for s in spoke_lines])
        if kwargs.get("title") is not None:
            self.content=self.content + f"<title>{kwargs.get("title")}</title>"


class SVGRectangle(SVGElement):
    def __init__(self, 
                 x : int, 
                 y : int, 
                 width : int, 
                 height : int, 
                 rx : float, 
                 ry : float,
                 **kwargs):
        self.element="rect"
        self.bounds=(x,y,x+width,y+height)
        self.attributes={**{
            "x":x, 
            "y":y,
            "width":width, 
            "height":height, 
            "rx":rx, 
            "ry":ry
        }, **kwarg_filter(kwargs, {"style_class", "fill", "stroke", "stroke_width", "fill_opacity"})}

        if kwargs.get("title") is None:
            self.content=""
        else:
            self.content=f"<title>{kwargs.get("title")}</title>"


class SVGRectangleWithSpokes(SVGElement):
    def __init__(self, 
                    x : int, 
                    y : int, 
                    width : int, 
                    height : int, 
                    spokes : int,
                    spoke_radius : int,
                    rot_degrees : int | None = None,
                    **kwargs):
        self.element="g"

        if spoke_radius is None:
            spoke_radius=sqrt(width/2)**2 + (height/2)**2
        

        if rot_degrees is None:
            rot_degrees=0
                    
        rectangle = SVGRectangle(x,y,width,height, 0,0,**kwargs)
        bounds=rectangle.bounds
        spoke_lines = []
        cx = x + (width/2)
        cy = y + (height/2)
        for spoke in range(0, spokes):
            t=min(spoke_radius,sqrt(width/2)**2 + (height/2)**2)
            θ=((2*pi*spoke/spokes)-(pi/2))+(rot_degrees/180*pi)

            if cos (θ) > 0: t = min(t, (width/2) / cos (θ))
            if cos (θ) < 0: t = min(t, (-width/2) / cos (θ))
            if sin (θ) > 0: t = min(t, (height/2) / sin (θ))
            if sin (θ) < 0: t = min(t, (-height/2) / sin (θ))
            spoke_svg=SVGLine(cx, 
                              cy, 
                              cx + (t * cos(θ)),
                              cy + (t * sin(θ)), 
                            **kwargs)
            spoke_lines.append(spoke_svg)
            tlx,tly,brx,bry=spoke_svg.bounds
            bounds = (min(bounds[0], tlx),
                        min(bounds[1], tly),
                        max(bounds[2], brx),
                        max(bounds[3], bry))
        self.attributes={}

        self.bounds=bounds
        self.content=str(rectangle)+"".join([str(s) for s in spoke_lines])
        if kwargs.get("title") is not None:
            self.content=self.content + f"<title>{kwargs.get("title")}</title>"
