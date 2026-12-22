from svgtext.core import SVGElement, kwarg_filter, bounds_from_points
from math import pi, sin, cos, atan, atan2, inf

TAU = 2 * pi

CUBIC_PATH_TEMPLATE = "C {cp1x},{cp1y} {cp2x},{cp2y} {ncpx},{ncpy}"
SVG_PATH_TEMPLATE = "<path class=\"{class_spec}\" d=\""

def dxdy(p1,p2):
    x1,y1 = p1
    x2,y2 = p2
    return (x2-x1, y2-y1)

def gradient_of_tangent_at_point_on_circle(circle_centre, point):
    dx,dy=dxdy(circle_centre, point)
    if dx != 0:
        g = -dy/dx
    else:
        g = inf
    return g

def gradient_to_radians(g):
    return atan(g)

def angular_bearing(origin, point):
    dy,dx = dxdy(origin, point)
    return atan2(dy,dx)

def point_offset(point, mag, rad):
    dx,dy=sin(rad)*mag, cos(rad)*mag
    return point[0]+dx, point[1]+dy

def flower(pos, 
           radius, 
           petals, 
           phase=1.0):
    centre = pos
    cx, cy = centre
    cr = radius

    n = petals
    even = (n%2 == 0)

    old = True

    if even:
        if old:
            n = int(n*2)
            skip = 1
            step = (TAU / n) * skip
        else:
            n = n
            skip = 1
            step = (TAU / n) * skip

    else:
        skip = int(n/2)
        step = (TAU / n) * skip
    
    
    
    paths = []
    pts = []
    mod_d = { 3  : 2.31, 
              5  : 2.165, 
              7  : 2.13, 
              9  : 2.115,
              11 : 2.108, 
              13 : 2.104, 
              15 : 2.101, 
              17 : 2.100,
              19 : 2.099,
              21 : 2.098,
              23 : 2.097,
              25 : 2.096,
              103 : 2.095,
              299 : 2.095, 
              399 : 2.095
            }
    
    if even:
        if old:
            (x0,y0) = point_offset(centre, cr*0.5, 0)
        else:
            (x0,y0) = point_offset(centre, cr, 0)
    else:
        (x0,y0) = point_offset(centre, cr, 0)
    start = "M {x},{y} ".format(x=x0, y=y0)
    pts.append((x0,y0))
    
    for i in range (0,n):
        
        if even:
            # old
            if old:
                (x1,y1) = point_offset(centre, cr*0.5, i * step)
                (x2,y2) = point_offset(centre, cr*0.5, (i+1) * ( step))
                if i%2 == 0:
                    mod_adj = -1 * phase
                else:
                    mod_adj = 1 * phase

                tang1 = angular_bearing((cx,cy), (x1,y1))
                tang2 = angular_bearing((cx,cy), (x2,y2))

                mod_dist = cr /2
                cp1x, cp1y = point_offset((x1,y1),mod_dist*mod_adj,tang1)
                cp2x, cp2y = point_offset((x2,y2),mod_dist*mod_adj,tang2)
            else:
                if i != n-1:
                    (x1,y1) = point_offset(centre, cr, i * step)
                    (x2,y2) = point_offset(centre, cr, (i+1)* step)
                    tang1 = atan(gradient_of_tangent_at_point_on_circle((cx,cy), (x1,y1)))
                    tang2 = atan(gradient_of_tangent_at_point_on_circle((cx,cy), (x2,y2)))
                    if i%2 == 0 :
                        tang1 = tang1 + pi
                        tang2 = tang2 + pi

                    if i==(n-1):
                        tang2 = tang2 + pi
                
                    mod_dist = ((cr*(mod_d.get(n,2.095)))/n) * (phase)
                    cp1x, cp1y = point_offset((x1,y1),mod_dist,tang1)
                    cp2x, cp2y = point_offset((x2,y2),mod_dist,tang2)


            
        else:
            (x1,y1) = point_offset(centre, cr, i * step)
            (x2,y2) = point_offset(centre, cr, (i+1) * (step))
            tang1 = atan(gradient_of_tangent_at_point_on_circle((cx,cy), (x1,y1)))
            tang2 = atan(gradient_of_tangent_at_point_on_circle((cx,cy), (x2,y2)))
            
            if i%2 == 0 :
                tang1 = tang1 + pi
                tang2 = tang2 + pi

            if i==(n-1):
                tang2 = tang2 + pi
                
            mod_dist = ((cr*(mod_d.get(n,2.095)))/n) * (phase)
            cp1x, cp1y = point_offset((x1,y1),mod_dist,tang1)
            cp2x, cp2y = point_offset((x2,y2),mod_dist,tang2)


        pts.append((x2,y2))
        pts.append((cp1x,cp1y))
        pts.append((cp2x,cp2y))

        cubic_d = {
            "cp1x" : cp1x,
            "cp1y" : cp1y,
            "cp2x" : cp2x,
            "cp2y" : cp2y,
            "ncpx" : x2,
            "ncpy" : y2,
        }
        
        paths.append(CUBIC_PATH_TEMPLATE.format(**cubic_d) )
   
    paths_lines = f"{start}{" ".join([s for s in paths])} Z"
    
    return paths_lines, pts


class SVGFlower(SVGElement):
    def __init__(self, 
                 x : float, 
                 y : float, 
                 radius : float, 
                 petals : float,
                 phase : float,
                 **kwargs):
        self.element="path"
        path, pts = flower((x,y), radius, petals, phase)
        self.bounds = bounds_from_points(pts)

        self.attributes={**{
            "d":path
        }, **kwarg_filter(kwargs, {"style_class", "stroke", "stroke_width", "fill", "fill_opacity"})}
        if kwargs.get("title") is None:
            self.content=""
        else:
            self.content=f"<title>{kwargs.get("title")}</title>"
        