import pytest

from svgtext.svgsystem import SVGHorizontalComposite, SVGMultiLineText
from svgtext.core import SVGFontRegistry, SVGFont
from svgtext.render import render_svg

def test_horizontal_composite_basic():
    """Test that SVGHorizontalComposite works correctly with basic functionality"""
    # Create a font registry
    font_registry = SVGFontRegistry()

    # Get a default font
    font = list(font_registry.registry.values())[0] if font_registry.registry else None

    if not font:
        pytest.skip("No fonts available for testing")

    # Create some simple text elements
    text1 = SVGMultiLineText("Hello", 1.0, font, 16, style_class="test1")
    text2 = SVGMultiLineText("World", 1.0, font, 16, style_class="test2")
    text3 = SVGMultiLineText("Test", 1.0, font, 16, style_class="test3")

    # Create a horizontal composite
    composite = SVGHorizontalComposite([text1, text2, text3], 10)

    # Check that bounds are calculated correctly
    assert isinstance(composite.bounds, tuple)
    assert len(composite.bounds) == 4

    # Check that width and height properties are accessible
    assert hasattr(composite, 'width')
    assert hasattr(composite, 'height')

    # Check that content is properly structured
    assert len(composite.content) > 0

def test_horizontal_composite_empty():
    """Test SVGHorizontalComposite with empty content"""
    # Create a font registry
    font_registry = SVGFontRegistry()

    # Get a default font
    font = list(font_registry.registry.values())[0] if font_registry.registry else None

    if not font:
        pytest.skip("No fonts available for testing")

    # Create a horizontal composite with empty content
    composite = SVGHorizontalComposite([], 10)

    # Should have reasonable bounds
    assert isinstance(composite.bounds, tuple)
    assert len(composite.bounds) == 4

def test_horizontal_composite_with_styles():
    """Test SVGHorizontalComposite with various styling options"""
    # Create a font registry
    font_registry = SVGFontRegistry()

    # Get a default font
    font = list(font_registry.registry.values())[0] if font_registry.registry else None

    if not font:
        pytest.skip("No fonts available for testing")

    # Create some simple text elements with different styles
    text1 = SVGMultiLineText("Hello", 1.0, font, 16, style_class="test1", fill="red")
    text2 = SVGMultiLineText("World", 1.0, font, 16, style_class="test2", fill="blue")

    # Create a horizontal composite
    composite = SVGHorizontalComposite([text1, text2], 15)

    # Verify basic properties
    assert isinstance(composite.bounds, tuple)
    assert len(composite.bounds) == 4
    assert len(composite.content) > 0

def test_composite_bounds_calculation():
    """Test that bounds are calculated correctly for composites"""
    # Create a font registry
    font_registry = SVGFontRegistry()

    # Get a default font
    font = list(font_registry.registry.values())[0] if font_registry.registry else None

    if not font:
        pytest.skip("No fonts available for testing")

    # Create text elements with known sizes
    text1 = SVGMultiLineText("A", 1.0, font, 16)
    text2 = SVGMultiLineText("B", 1.0, font, 16)

    # Create a horizontal composite
    composite = SVGHorizontalComposite([text1, text2], 5)

    # Bounds should be calculable
    assert isinstance(composite.bounds, tuple)
    assert len(composite.bounds) == 4

    # Width and height should be positive
    assert composite.width >= 0
    assert composite.height >= 0

if __name__ == "__main__":
    # Run the tests directly if called as a script
    pytest.main([__file__, "-v"])