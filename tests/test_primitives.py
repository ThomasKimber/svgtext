import pytest
from unittest.mock import Mock

from svgtext.shapes.primitives import SVGLine, SVGCircle, SVGCircleWithSpokes, SVGRectangle, SVGRectangleWithSpokes
from svgtext.core import SVGFontRegistry, SVGFont

def test_svg_line():
    """Test SVGLine functionality"""
    # Create a line
    line = SVGLine(0, 0, 100, 100, stroke="red", stroke_width=2)

    # Check properties
    assert line.element == "line"
    assert hasattr(line, 'attributes')
    assert hasattr(line, 'bounds')
    assert hasattr(line, 'content')

    # Check bounds calculation
    assert line.bounds == (0, 0, 100, 100)

    # Check attributes
    assert line.attributes["x1"] == 0
    assert line.attributes["y1"] == 0
    assert line.attributes["x2"] == 100
    assert line.attributes["y2"] == 100
    assert line.attributes["stroke"] == "red"
    assert line.attributes["stroke-width"] == 2

def test_svg_circle():
    """Test SVGCircle functionality"""
    # Create a circle
    circle = SVGCircle(50, 100, 100, fill="blue", stroke="black", stroke_width=2)

    # Check properties
    assert circle.element == "circle"
    assert hasattr(circle, 'attributes')
    assert hasattr(circle, 'bounds')

    # Check bounds calculation (should be from cx to cx+2*r, cy to cy+2*r)
    assert circle.bounds == (100, 100, 200, 200)

    # Check attributes
    assert circle.attributes["r"] == 50
    assert circle.attributes["cx"] == 150  # cx + r
    assert circle.attributes["cy"] == 150  # cy + r
    assert circle.attributes["fill"] == "blue"
    assert circle.attributes["stroke"] == "black"
    assert circle.attributes["stroke-width"] == 2

def test_svg_circle_with_title():
    """Test SVGCircle with title attribute"""
    circle = SVGCircle(50, 100, 100, title="Test Circle")

    # Check content has title
    assert "<title>Test Circle</title" in circle.content

def test_svg_circle_with_spokes():
    """Test SVGCircleWithSpokes functionality"""
    # Create a circle with spokes
    circle_with_spokes = SVGCircleWithSpokes(50, 100, 100, 8, spoke_radius=30, stroke="red", stroke_width=1)

    # Check properties
    assert circle_with_spokes.element == "g"  # Group element
    assert hasattr(circle_with_spokes, 'attributes')
    assert hasattr(circle_with_spokes, 'bounds')
    assert hasattr(circle_with_spokes, 'content')

    # Check that content exists
    assert len(circle_with_spokes.content) > 0

    # Bounds should encompass both circle and spokes
    assert len(circle_with_spokes.bounds) == 4

def test_svg_rectangle():
    """Test SVGRectangle functionality"""
    # Create a rectangle
    rect = SVGRectangle(10, 10, 100, 50, 5, 5, fill="green", stroke="black", stroke_width=2)

    # Check properties
    assert rect.element == "rect"
    assert hasattr(rect, 'attributes')
    assert hasattr(rect, 'bounds')

    # Check bounds calculation
    assert rect.bounds == (10, 10, 110, 60)

    # Check attributes
    assert rect.attributes["x"] == 10
    assert rect.attributes["y"] == 10
    assert rect.attributes["width"] == 100
    assert rect.attributes["height"] == 50
    assert rect.attributes["rx"] == 5
    assert rect.attributes["ry"] == 5
    assert rect.attributes["fill"] == "green"
    assert rect.attributes["stroke"] == "black"
    assert rect.attributes["stroke-width"] == 2

def test_svg_rectangle_with_title():
    """Test SVGRectangle with title attribute"""
    rect = SVGRectangle(10, 10, 100, 50, 0, 0, title="Test Rectangle")

    # Check content has title
    assert "<title>Test Rectangle</title" in rect.content

def test_svg_rectangle_with_spokes():
    """Test SVGRectangleWithSpokes functionality"""
    # Create a rectangle with spokes
    rect_with_spokes = SVGRectangleWithSpokes(10, 10, 100, 50, 4, 30, stroke="blue", stroke_width=1)

    # Check properties
    assert rect_with_spokes.element == "g"  # Group element
    assert hasattr(rect_with_spokes, 'attributes')
    assert hasattr(rect_with_spokes, 'bounds')
    assert hasattr(rect_with_spokes, 'content')

    # Check that content exists
    assert len(rect_with_spokes.content) > 0

    # Bounds should encompass both rectangle and spokes
    assert len(rect_with_spokes.bounds) == 4

def test_primitive_bounds_calculation():
    """Test that bounds are calculated correctly for all primitives"""
    # Test line bounds
    line = SVGLine(10, 20, 100, 200)
    assert line.bounds == (10, 20, 100, 200)

    # Test circle bounds
    circle = SVGCircle(25, 50, 50)  # r=25, center at (50,50)
    assert circle.bounds == (50, 50, 100, 100)  # cx to cx+2*r, cy to cy+2*r

    # Test rectangle bounds
    rect = SVGRectangle(10, 10, 50, 30, 0, 0)
    assert rect.bounds == (10, 10, 60, 40)

def test_primitive_with_style_classes():
    """Test primitive shapes with style classes"""
    # Test with style class
    line = SVGLine(0, 0, 100, 100, style_class="my-line")
    assert line.attributes.get("class") == "my-line"

    circle = SVGCircle(50, 100, 100, style_class="my-circle")
    assert circle.attributes.get("class") == "my-circle"

    rect = SVGRectangle(10, 10, 100, 50, 0, 0, style_class="my-rect")
    assert rect.attributes.get("class") == "my-rect"

if __name__ == "__main__":
    # Run the tests directly if called as a script
    pytest.main([__file__, "-v"])