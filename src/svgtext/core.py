from typing import Self
import os
from importlib.resources import files
from fontTools import ttLib
import base64
from PIL import ImageFont
from PIL.ImageFont import FreeTypeFont
from math import inf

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

def kwarg_filter(kwargs, keys):
    subs = {"style_class" : "class", 
            "fill" : "fill", 
            "stroke" : "stroke", 
            "stroke_width" : "stroke-width",
            "fill_opacity" : "fill-opacity",
            "title" : "title"}
    return {subs.get(k,k):v for k,v in kwargs.items() if k in keys}

def encode_data_to_base64_uri(font_file_loc):
    with open(font_file_loc, "rb") as font_file:
        file_bytes=font_file.read()
    font_data_b64=base64.b64encode(file_bytes).decode("ascii")
    return f"data:application/x-font-ttf;base64,{font_data_b64}"

class SVGElement:
    element:str
    attributes: dict
    content : Self
    bounds : tuple[float, float, float, float]

    def __init__(self, 
                 element : str, 
                 attributes: dict,
                 content: Self):
        self.element=element
        self.attributes = attributes
        self.content = content

    @property
    def width(self):
        return self.bounds[2]-self.bounds[0]

    @property
    def height(self):
        return self.bounds[3]-self.bounds[1]


    def __str__(self):
        attr_string = " ".join([f"{k}=\"{v}\"" for k,v in self.attributes.items()])
        return f"<{self.element} {attr_string}>{str(self.content)}</{self.element}>"


class SVGStyle(SVGElement):
    def __init__(self, 
                 style_blocks : list[str],
                 ):
        self.element='style'
        self.attributes={
            "type" : "text/css"
        }
        self.content = "\n".join(style_blocks)


class SVGViewBox(SVGElement):
    def __init__(self,
                 window_x : int, 
                 window_y : int, 
                 window_w : int, 
                 window_h : int, 
                 width : int, 
                 height : int,
                 content : SVGElement,
                 style : SVGStyle | None = None,
                 defs : SVGElement | None = None):
        self.element='svg'
        self.attributes = {
            "xmlns":"http://www.w3.org/2000/svg",
            "viewBox" : f"{window_x} {window_y} {window_w} {window_h}",
            "width" : width, 
            "height" : height,
        }
        self.content = content
        if defs is not None:
            self.defs = defs
        else:
            self.defs = None
        if style is not None:
            self.style = style
        else:
            self.style = None

    def __str__(self):
        attr_string = " ".join([f"{k}=\"{v}\"" for k,v in self.attributes.items()])
        if self.defs is not None:
            defs_string = str(self.defs)
        else:
            defs_string = ""
        if self.style is not None:
            style_string = str(self.style)
        else:
            style_string = ""
        return f"<{self.element} {attr_string}>{style_string}{defs_string}{str(self.content)}</{self.element}>"


class SVGFontRegistry:

    def __init__(self, fonts : list[str] | None = None):
        if fonts is None:
            fonts=[str(f) for f in files("svgtext.fonts").iterdir() if f.is_file and str(f).lower().endswith(".ttf")]
        self.fonts=fonts
        self.registry={}
        for f_path in fonts:
            if os.path.isfile(f_path) and f_path.endswith(".ttf"):
                font = ttLib.TTFont(f_path)
                self.registry[str(font['name'].names[4])]=SVGFont(f_path, str(font['name'].names[4]))

    def css_style(self, 
                  include_fonts : list[str] | None=None)->str:
        # Emit style-formatted css code that encodes the fonts for wider use
        font_style=[]
        font_class_defs=[]
        if include_fonts is None:
            include_fonts=[]
        for font_name, style, font_class_def in [(n,f.css_font_style_string(), f.css_class_string()) 
                                                 for n,f in self.registry.items() if n in include_fonts]:
            font_style.append(style)
            font_class_defs.append(font_class_def)
        
        return "\n".join(font_style) + "\n".join(font_class_defs)


class SVGFont:
    font_file_loc : str
    font_family_name : str

    def __init__(self, font_file_loc, font_family_name):
        self.font_file_loc=font_file_loc
        self.font_family_name=font_family_name
        self.font_class_name=f"font_{self.font_family_name.lower().replace(" ", "_")}"

    def css_font_style_string(self)->str:

        return f"""@font-face {{
                font-family:'{self.font_family_name}';
                src:url({encode_data_to_base64_uri(self.font_file_loc)}) format('truetype');
                }}
        """
    def css_class_string(self)->str:
        return f""".{self.font_class_name}{{font-family:'{self.font_family_name}';}}\n"""

    def getImageFont(self, fontsize)->FreeTypeFont:
        return ImageFont.truetype(self.font_file_loc, fontsize)
