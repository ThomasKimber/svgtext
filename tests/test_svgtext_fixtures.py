import pytest
import random
from math import inf, isfinite

from svgtext.core import SVGViewBox
from svgtext.svgsystem import SVGHorizontalComposite, SVGVerticalComposite, SVGTransformMatrix, SVGGroupComposite
from svgtext.shapes.gielis import SVGGielis
from svgtext.shapes.primitives import SVGRectangle
from svgtext.shapes.svgflower import SVGFlower

Bounds = tuple[float, float, float, float] 

def colour_randomiser():
    """Return a colour from an internally defined pallette"""
    colours = {
        "garnet" : "#ca2020", 
        "buttercup" : "#dbac01", 
        "jade" : "#05776a", 
        "topaz" : "#246bcd"
    }
    return random.choice(list(colours.values()))

def gielis_subtype_randomiser()->tuple:
    """Produce random values for population into a gielis superformula"""
    random_float = (random.random()-0.5)*10
    m1_m2_equal = random.choice([True, False])
    n1_n2_equal = random.choice([True, False])
    n1_n3_equal = random.choice([True, False])
    n2_n3_equal = random.choice([True, False])
    a_b_equal = random.choice([True, True])
    
    m1=(random.random())*15

    if m1_m2_equal:
        m2=m1
    else:
        m2=(random.random())*15

    n1 = (random.random()*2)+0.75
    if n1_n2_equal:
        n2 = n1
    else:
        n2=((random.random()*2)-1)*n1

    if n1_n3_equal:
        n3 = n1
    else:
        n3=(random.random())*2

    if n2_n3_equal and not n1_n3_equal:
        n3 = n2
    else:
        n3=(random.random())*5

    a = (random.random()*2)+1
    if a_b_equal:
        b=a
    else:
        b=(random.random()*2)+1
    return m1,m2,n1,n2,n3,a,b




def _normalised(b: Bounds) -> Bounds:
    x0, y0, x1, y1 = b
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

@pytest.fixture(scope='session')
def gielis_grid()->SVGViewBox:
    return gen_gielis_grid(10,10)

def gen_gielis_grid(rows : int,
                    columns : int)->SVGViewBox:
    row_content=[]
    for row in range(0,rows):
        shapes=[]
        for i in range(0,columns):
            shape_ok=True
            while shape_ok:
                shape_ok=True
                random_parms = gielis_subtype_randomiser()
                raw_shape = SVGGielis(0,0,*random_parms)
                sx0, sy0, sx1, sy1 = _normalised(raw_shape.bounds)
                w_s, h_s = sx1 - sx0, sy1 - sy0
                shape_ok = not all(map(isfinite, (w_s, h_s))) and not all(map(lambda x: x==0, (w_s, h_s)))

            
            shape_radius = max(max(raw_shape.bounds[0], raw_shape.bounds[2]), max(raw_shape.bounds[1], raw_shape.bounds[3]))
            stroke_width = shape_radius/50
            m1,m2,n1,n2,n3,a,b = [str(p)[0:5] for p in random_parms]
            shape = SVGGroupComposite(
                [
                SVGRectangle(raw_shape.bounds[0],
                            raw_shape.bounds[1],
                            raw_shape.bounds[2]-raw_shape.bounds[0], 
                            raw_shape.bounds[3]-raw_shape.bounds[1],
                            0,
                            0, 
                            fill="#ffa0a0", fill_opacity="0.5"),
                SVGGielis(0,0,*random_parms, 
                        fill=colour_randomiser(), 
                        stroke=colour_randomiser(), 
                        stroke_width=stroke_width, 
                        fill_opacity="1.0",
                        title=f"gielis(m1={m1} m2={m2} n1={n1} n2={n2} n3={n3} a={a} b={b}")]
                )
            aspect = (shape.bounds[2]-shape.bounds[0])/(shape.bounds[3]-shape.bounds[1])
            g_box = SVGTransformMatrix.resize_to_bounds(shape, (0,0,20,20), preserve_aspect=True)
            g_box.bounds = (0,0,20,20)
            shapes.append(g_box)

        row_content.append( SVGHorizontalComposite(
            shapes,
            1))
    vertical_composite = SVGVerticalComposite(
            row_content,
            1
        )
    canvas = SVGViewBox(
        vertical_composite.bounds[0], 
        vertical_composite.bounds[1], 
        vertical_composite.width, 
        vertical_composite.height,
        800,
        800, 
        content=vertical_composite
    )
    return canvas

def flower_subtype_randomiser():
    radius = (random.random()*10)+5
    petals = (int(random.random()*10))+3
    phase = (random.random()*15)-7.5
    return radius, petals, phase


def bounds_from_points(pts):
    min_x = inf
    min_y= inf 
    max_x= -inf 
    max_y= -inf
    
    for x,y in pts:
        min_x = min(min_x, x)
        min_y = min(min_y, y)
        max_x = max(max_x, x)
        max_y = max(max_y, y)
    return min_x, min_y, max_x, max_y

@pytest.fixture(scope='session')
def flower_grid()->SVGViewBox:
    return gen_flower_grid(10,10)

def gen_flower_grid(rows : int, 
                    columns : int)->SVGViewBox:
    row_content=[]
    for row in range(0,rows):
        shapes=[]
        for i in range(0,columns):
            
            random_parms = flower_subtype_randomiser()
            #print(random_parms)
            shape_ok=True
            while shape_ok:
                shape_ok=True
                random_parms = flower_subtype_randomiser()
                raw_shape = SVGFlower(0,0,*random_parms)
                sx0, sy0, sx1, sy1 = _normalised(raw_shape.bounds)
                w_s, h_s = sx1 - sx0, sy1 - sy0
                shape_ok = not all(map(isfinite, (w_s, h_s))) and not all(map(lambda x: x==0, (w_s, h_s)))

            
            shape_radius = max(max(raw_shape.bounds[0], raw_shape.bounds[2]), max(raw_shape.bounds[1], raw_shape.bounds[3]))
            stroke_width = shape_radius/50
            pr, pp, pf = [str(p)[0:5] for p in random_parms]
            r_colour = colour_randomiser()
            shape = SVGGroupComposite(
                [
                SVGRectangle(raw_shape.bounds[0],
                            raw_shape.bounds[1],
                            raw_shape.bounds[2]-raw_shape.bounds[0], 
                            raw_shape.bounds[3]-raw_shape.bounds[1],
                            0,
                            0, 
                            fill="#ffa0a0", fill_opacity="0.5",title=str(random_parms)),
                
                SVGFlower(0,0,*random_parms, 
                        fill=r_colour, 
                        stroke=r_colour, 
                        stroke_width=stroke_width, 
                        fill_opacity="1.0",
                        title=f"flower(r={pr},p={pp},f={pf}")]
                )
            aspect = (shape.bounds[2]-shape.bounds[0])/(shape.bounds[3]-shape.bounds[1])
            g_box = SVGTransformMatrix.resize_to_bounds(shape, (0,0,20,20), preserve_aspect=True)
            g_box.bounds = (0,0,20,20)
            shapes.append(g_box)

        row_content.append( SVGHorizontalComposite(
            shapes,
            1))
    vertical_composite = SVGVerticalComposite(
            row_content,
            1
        )
    canvas = SVGViewBox(
        vertical_composite.bounds[0], 
        vertical_composite.bounds[1], 
        vertical_composite.width, 
        vertical_composite.height,
        800,
        800,
        content = vertical_composite
    )
    return canvas