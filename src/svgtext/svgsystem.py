

from typing import Optional, Tuple, TypeAlias, Union

from dataclasses import dataclass
from abc import ABC, abstractmethod

from svgtext import textlayout, htmltext
from svgtext.core import SVGFont, SVGElement, kwarg_filter
from svgtext.transforms import SVGTransformMatrix
from svgtext.shapes.primitives import SVGCircle, SVGCircleWithSpokes
from svgtext.shapes.primitives import SVGRectangle, SVGRectangleWithSpokes
from svgtext.shapes.primitives import SVGLine
from pandas import DataFrame
from itertools import starmap


Dimensions: TypeAlias = tuple[int, int]
Margins: TypeAlias = tuple[int, int, int, int]


class SVGPanelStyle:
    title_bar_fill : str
    panel_canvas_fill : str
    stroke : str
    stoke_width : str
    opacity : float
    
    def __init__(   self, 
                    title_bar_fill="white",
                    panel_canvas_fill="white",
                    stroke="black",
                    stroke_width="1px",
                    opacity=1.0 ):
        self.title_bar_fill = title_bar_fill 
        self.panel_canvas_fill = panel_canvas_fill 
        self.stroke = stroke 
        self.stroke_width = stroke_width 
        self.opacity = opacity 

class SVGGroupComposite(SVGElement):
    def __init__(self, 
                 content: list[SVGElement], 
                 padding: float = 0.0, **kwargs):
        self.element = "g"

        if content:
            x0s, y0s, x1s, y1s = zip(*(c.bounds for c in content))
            x0, y0, x1, y1 = min(x0s), min(y0s), max(x1s), max(y1s)
        else:
            x0 = y0 = x1 = y1 = 0.0

        self.bounds = (float(x0 - padding), float(y0 - padding),
                       float(x1 + padding), float(y1 + padding))
        self.content = content
        self.attributes = kwarg_filter(kwargs, {"style_class"})

    def __str__(self):
        attr_string = " ".join([f"{k}=\"{v}\"" for k,v in self.attributes.items()])
        str_content = "".join([str(s.content) for s in self.content])
        return f"<{self.element} {attr_string}>{str_content}</{self.element}>"


class SVGVerticalComposite(SVGElement):
    def __init__(self, 
                 contents: list[SVGElement],
                 padding : int, 
                 **kwargs
                 ):
        self.element='g'
        aligned_components=[]
        y_val=0
        bounds = (0.0,0.0,0.0,0.0)

        for component_i in range(0, len(contents)):
            transform=SVGTransformMatrix.move_to_location(contents[component_i], (0,y_val))
            #aligned_components.append(
            #    str(transform).replace("%%placeholder%%",str(contents[component_i])))
            aligned_components.append(transform)
            y_val=y_val + contents[component_i].height + padding
            tlx,tly,brx,bry=contents[component_i].bounds
            bounds = (min(bounds[0], tlx),
                      min(bounds[1], tly),
                      max(bounds[2], tlx+brx),
                      max(bounds[3], y_val))

        self.content=aligned_components
        self.bounds=bounds
        self.attributes={**{
                    "x" : 0, 
                    "y" : 0     }, **kwarg_filter(kwargs, {"style_class"})}

    def __str__(self):
        attr_string = " ".join([f"{k}=\"{v}\"" for k,v in self.attributes.items()])
        str_content = "".join([str(s.content) for s in self.content])
        return f"<{self.element} {attr_string}>{str_content}</{self.element}>"


class SVGHorizontalComposite(SVGElement):
    def __init__(self, 
                 contents: list[SVGElement],
                 padding : int, 
                 **kwargs
                 ):
        self.element='g'
        aligned_components=[]
        x_val=0.0
        bounds = (0,0,0,0)

        for component_i in range(0, len(contents)):
            transform=SVGTransformMatrix.move_to_location(contents[component_i],(x_val,0))
            #aligned_components.append(
            #    str(transform).replace("%%placeholder%%",str(contents[component_i])))
            aligned_components.append(transform)
            x_val=x_val + contents[component_i].width + padding
            tlx,tly,brx,bry=contents[component_i].bounds
            bounds = (float(min(bounds[0], tlx - padding)),
                      float(min(bounds[1], tly - padding)),
                      float(max(bounds[2], x_val)),
                      float(max(bounds[3], tly+bry + padding)))

        self.content= aligned_components
        self.bounds=bounds
        self.attributes={**{
                    "x" : 0, 
                    "y" : 0     }, **kwarg_filter(kwargs, {"style_class"})}

    def __str__(self):
        attr_string = " ".join([f"{k}=\"{v}\"" for k,v in self.attributes.items()])
        str_content = "".join([str(s.content) for s in self.content])
        return f"<{self.element} {attr_string}>{str_content}</{self.element}>"


class SVGMultiLineText(SVGElement):
    def __init__(self, 
                 text : str, 
                 linespace : float,
                 font : SVGFont,
                 fontsize : float,
                 **kwargs):
        self.element='text'
        self.attributes={**
                         {
            "x" : 0, 
            "y" : 0,
            "style" : f"""font-family: {font.font_family_name}; font-size: {fontsize};""",
        }, **kwarg_filter(kwargs, {"style_class"})}
        self.layout=textlayout.TextMultiLine((0,0), text, linespace, font.getImageFont(fontsize))
        # Adjust bounds for text-height
        tlx,tly,brx,bry=self.layout.bounds
        self.bounds=tlx,tly,brx,bry

        if "title" in kwargs:
            optional_title = f"<title>{kwargs.get("title", "")}</title>"
        else:
            optional_title=""
        self.content=optional_title + self.layout._svg_stub(**kwargs)


class SVGMultiSpanText(SVGElement):
    def __init__(self, 
                 span_markup : list[list[tuple[str,dict[dict]]]],
                 linespace : float,
                 font : SVGFont,
                 fontsize : float,
                 **kwargs):
        self.element='text'
        self.attributes={**
                         {
            "x" : 0, 
            "y" : 0,
            "style" : f"""font-family: {font.font_family_name}; font-size: {fontsize};""",
        }, **kwarg_filter(kwargs, {"style_class"})}

        x,y = self.attributes.get("x"), self.attributes.get("y")
        fm_ascent, fm_descent = font.getImageFont(fontsize).getmetrics()
        top_offset=fm_ascent
        self.layout=textlayout.TextMultiSpan((x,y+top_offset), span_markup, linespace, font.getImageFont(fontsize))
        # Adjust bounds for text-height
        tlx,tly,brx,bry=self.layout.bounds
        self.bounds=tlx,tly,brx,bry

        if "title" in kwargs:
            optional_title = f"<title>{kwargs.get("title", "")}</title>"
        else:
            optional_title=""
        self.content=optional_title + self.layout._svg_stub(**kwargs)


class SVGDataGridLayout(SVGElement):
    def __init__(self,
                 frame : DataFrame, 
                 column_parameters : dict,
                 show_headers: bool,
                 headerfont: SVGFont, 
                 headerfontsize: float, 
                 datafont : SVGFont, 
                 datafontsize : float,
                 row_column_padding : tuple[float, float]):

        self.attributes={}
        self.element="g"

        header_row_adj=0
        self.row_count = len(frame)
        self.columns = frame.columns
        self.column_count = len(self.columns)
        max_row_height={}
        max_col_width={}
        rows=[]
        cells=[]
        if show_headers:
            r=0
            header_row_adj=1
            for c in range(0,self.column_count):
                if r not in max_row_height.keys():
                    max_row_height[r]=0
                if c not in max_col_width.keys(): # i.e. it's the first loop around (r=0)
                    max_col_width[c]=0
                data = "\n".join([str(frame.columns[c])[slice(*ww)] for ww in textlayout.word_wrap(str(frame.columns[c]),35, " ")])
                font=headerfont
                fontsize=headerfontsize
                linespace=1.0
                #cell_content = SVGMultiLineText(data, linespace, font, fontsize)
                markup = htmltext.html_to_markup(f"<b>{data}</b>".replace("\n",""), 35)
                cell_content = SVGMultiSpanText(markup, linespace, font, fontsize)
                content_bounds = cell_content.bounds
                bounds_width=content_bounds[2]-content_bounds[0]
                bounds_height=content_bounds[3]-content_bounds[1]
                if bounds_width>max_col_width[c]:
                    max_col_width[c]=bounds_width
                if bounds_height>max_row_height[r]:
                    max_row_height[r]=bounds_height
        # The width of each column is equal to the width of the widest cell in that column, and the height of
        # each row is equal to the tallest cell in each row. 
                cells.append((cell_content, content_bounds,None))
            rows.append(cells)

        for r in range(0,self.row_count):
            if r+header_row_adj not in max_row_height.keys():
                max_row_height[r+header_row_adj]=0
            cells=[]
            for c in range(0,self.column_count):
                if c not in max_col_width.keys(): # i.e. it's the first loop around (r=0)
                    max_col_width[c]=0
                data = "\n".join([str(frame.iloc[r,c])[slice(*ww)] for ww in textlayout.word_wrap(str(frame.iloc[r,c]),35, " ")])
                if len(data)==0:
                    data=" "
                font=datafont
                fontsize=datafontsize
                linespace=1.0
                #cell_content = SVGMultiLineText(data, linespace, font, fontsize)
                markup = htmltext.html_to_markup(data.replace("\n",""), 35)
                cell_content = SVGMultiSpanText(markup, linespace, font, fontsize)
                content_bounds = cell_content.bounds
                bounds_width=content_bounds[2]-content_bounds[0]
                bounds_height=content_bounds[3]-content_bounds[1]
                if bounds_width>max_col_width[c]:
                    max_col_width[c]=bounds_width
                if bounds_height>max_row_height[r+header_row_adj]:
                    max_row_height[r+header_row_adj]=bounds_height
        # The width of each column is equal to the width of the widest cell in that column, and the height of
        # each row is equal to the tallest cell in each row. 
                cells.append((cell_content, content_bounds,None))
            rows.append(cells)

        row_padding, column_padding = row_column_padding
        self.bounds = (0,
                       0,
                       sum(max_col_width.values())+(column_padding * (self.column_count-1)), 
                       sum(max_row_height.values())+(row_padding * (self.row_count-1)))
        
        full_width = self.bounds[2]-self.bounds[0]
        full_height = self.bounds[3]-self.bounds[1]
        row_padding = row_padding/full_height
        column_padding = column_padding/full_width

        row_loc=0
        for r in range(0,self.row_count+header_row_adj):
            col_loc=0
            for c in range(0,self.column_count):
                cell_width=max_col_width[c]/self.bounds[2]
                cell_height=max_row_height[r]/self.bounds[3]

                content, cell_bounds, transform = rows[r][c]

                natural_width = (cell_bounds[2]-cell_bounds[0])/self.bounds[2]
                natural_height=(cell_bounds[3]-cell_bounds[1])/self.bounds[3]
                
                cell_transform_group = SVGTransformMatrix.resize_to_bounds(                        
                    content,
                    (col_loc*full_width,
                     row_loc*full_height,
                     (col_loc+natural_width)*full_width,
                     (row_loc+natural_height)*full_height)
                     )
                transformed_bounds=[v for q in (starmap(cell_transform_group._apply, 
                                                        [(x,y) for x,y in zip(cell_bounds[::2], cell_bounds[1::2])])) 
                                                        for v in q]

                rows[r][c]=(str(content), cell_bounds, cell_transform_group, transformed_bounds)

                col_loc=col_loc+cell_width+column_padding

            row_loc=row_loc+cell_height+row_padding

        b_br_x, b_br_y = 0,0
        for r in range(0,self.row_count+header_row_adj):
            for c in range(0,self.column_count):
                _,_,_,t_bounds=rows[r][c]
                if t_bounds[2]>b_br_x:
                    b_br_x=t_bounds[2]
                if t_bounds[3]>b_br_y:
                    b_br_y=t_bounds[3]
        self.bounds = (0,0,b_br_x,b_br_y)
        self.cells=[cel for row in rows for cel in row]
        grid_c=[]
        for cell,bounds,transform,transformed_bounds in self.cells:
            #grid_c.append(str(transform).replace("%%placeholder%%", str(cell)))
            grid_c.append(str(transform))
        self.content = "\n".join([gc for gc in grid_c])



class SVGTitledPanelFromContent(SVGElement):
    """Defines a panel with a title-bar located at the top and contents provided by some SVGElement"""
    def __init__(self, 
                 identifier : str, 
                 title_text : str, 
                 title_font : SVGFont,
                 title_font_size : int, 
                 title_margins : tuple[int, int, int, int],
                 content_element : SVGElement,
                 corner_radii : tuple[int, int, int, int],
                 content_margins : tuple[int, int, int, int],
                 panel_style : SVGPanelStyle,
                **kwargs
                 ):
        # Collate information necessary for sizing the panel
        # Note that in this form, the content (and title) 100% determine the final panel's size
        # There may be other generation methods where the panel dimensions are determined in 
        # a different way, with the content being resized/scaled to fit - that alternate form
        # of generation is not currently addressed here.

        #TODO: Consider replacing this with a SVGMultiSpanText enabling more control
        title_text_markup = htmltext.html_to_markup(title_text, 65)
        title_text_element = SVGMultiSpanText(title_text_markup,1.0, title_font, title_font_size) # n.b. consider hover/title text and/or a-href information
        f_ascent, f_descent=title_font.getImageFont(title_font_size).getmetrics()
        min_width=max([content_element.width+ sum([content_margins[0], content_margins[2]]), (title_text_element.width + sum([title_margins[0], title_margins[2]]))])
        min_height=content_element.height + title_text_element.height + sum([content_margins[1] , content_margins[3]]) + sum([title_margins[1], title_margins[3]])

        panel_element = SVGSizedPanelOutline(identifier, 
                                       width=min_width, 
                                       height=min_height,
                                       title_bar_height=title_text_element.height+ sum([title_margins[1], title_margins[3]]),
                                       corner_radii=corner_radii,
                                       panel_style=panel_style,
                                       kwargs=kwargs
                                       )

        self.bounds=(0,0,min_width, min_height)
        self.element="g"

        content_element_transform = SVGTransformMatrix.move_to_location(content_element,
                                                                        (content_margins[0], 
                                                                         title_text_element.height + content_margins[1]+ sum([title_margins[1], title_margins[3]])))
        title_element_transform = SVGTransformMatrix.move_to_location(title_text_element,(title_margins[0], title_margins[1]))

#        self.content=str(panel_element) + str(title_element_transform).replace("%%placeholder%%",str(title_text_element)) + str(content_element_transform).replace("%%placeholder%%", str(content_element))
        self.content=str(panel_element) + str(title_element_transform) + str(content_element_transform)
        
        self.attributes={**{
            "id" : identifier
            }, **kwarg_filter(kwargs, {"style_class"})}




class SVGSizedPanelOutline(SVGElement):
    def __init__(
            self,
                identifier : str, 
                width : int, 
                height: int, 
                title_bar_height : int,
                corner_radii: tuple[int, int, int, int],
                panel_style : SVGPanelStyle,
                **kwargs):
        self.element="g"
        tlr,trr,brr,blr=tuple([min([v,title_bar_height]) for v in corner_radii])
        x,y=(0,0)
        title_path = f"M {x} {y+(title_bar_height)} L {x} {y+tlr} Q {x} {y} {x+tlr} {y} L {x+width-trr} {y} Q {x+width} {y} {x+width} {y+trr} L {width+x} {y+title_bar_height} Z"
        canvas_path = f"M {x+width} {y+title_bar_height} L {x+width} {y+height-brr} Q {x+width} {y+height} {x+width-brr} {y+height} L {x+blr} {y+height} Q {x} {y+height} {x} {y+height-blr} L {x} {y+title_bar_height} Z"    
        self.content=f"""<path d="{title_path}" stroke="{panel_style.stroke}" stroke-width="{panel_style.stroke_width}" fill="{panel_style.title_bar_fill}" opacity="{panel_style.opacity}" />""" +\
        f"""<path d="{canvas_path}" stroke="{panel_style.stroke}" stroke-width="{panel_style.stroke_width}" fill="{panel_style.panel_canvas_fill}" opacity="{panel_style.opacity}" />"""

        self.attributes={**{
            "id" : identifier
            }, **kwarg_filter(kwargs, {"style_class"})}


class SVGDebugLayoutGrid(SVGElement):
    """Defines a background of measurement lines laid out in a grid over which objects can be located"""
    def __init__(self, 
                 identifier : str,
                 x : int, 
                 y : int, 
                 width : int, 
                 height : int, 
                 gridcolour : str,
                 grid_x_range_partitions : tuple[int, int, int],
                 grid_y_range_partitions : tuple[int, int, int],
                 axes_font: SVGFont, 
                 axes_font_size : str,
                 margins : Margins,
                 **kwargs
                 ):
        self.element="g"
        self.attributes={**{"id":identifier}, **kwarg_filter(kwargs, {"class"})}
        outer_rectangle=SVGRectangle(x=0, 
                                     y=0,
                                     width=width,
                                     height=height,
                                     rx=0,
                                     ry=0, 
                                     style_class="layout_rect")

        inner_rectangle=SVGRectangle(x=margins[0], 
                                     y=margins[1],
                                     width=width-(margins[0]+margins[2]),
                                     height=height-(margins[1]+margins[3]),
                                     rx=0,
                                     ry=0, 
                                     style_class="layout_line")
        
        diagonal=SVGLine(x1=margins[0], 
                                     y1=margins[1],
                                     x2=width-margins[2],
                                     y2=height-margins[3],
                                     style_class="layout_line")

        scale_x=(width-(margins[0]+margins[2]))/(grid_x_range_partitions[1]-grid_x_range_partitions[0])
        scale_y=(height-(margins[1]+margins[3]))/(grid_y_range_partitions[1]-grid_y_range_partitions[0])
        cell_width=(grid_x_range_partitions[1]-grid_x_range_partitions[0])/(grid_x_range_partitions[2])
        cell_height=(grid_y_range_partitions[1]-grid_y_range_partitions[0])/(grid_y_range_partitions[2])

        layout_lines=[]
        grid_axes_ticklabels=[]
        for v_lines in range(0,grid_x_range_partitions[2]+1):
            layout_lines.append(SVGLine(x1=margins[0]+(cell_width*v_lines*scale_x), 
                                        y1=margins[1],
                                        x2=margins[0]+(cell_width*v_lines*scale_x),
                                        y2=height-margins[3],
                                        style_class="layout_line"))


        for h_lines in range(0,grid_y_range_partitions[2]+1):
            layout_lines.append(SVGLine(x1=margins[0], 
                                        y1=margins[1]+(cell_height*h_lines*scale_y),
                                        x2=width-margins[2],
                                        y2=margins[1]+(cell_height*h_lines*scale_y),
                                        style_class="layout_line"))
            
        blocks =[
                outer_rectangle
                ]
        
        blocks.extend(layout_lines)
        
        self.content="\n".join([
            str(s) for s in blocks
        ])
        
