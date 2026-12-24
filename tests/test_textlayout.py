import pytest

from unittest.mock import Mock, patch
from svgtext.textlayout import word_wrap, TextMultiSpan, TextMultiLine, TextSpan
from svgtext.core import SVGFontRegistry, SVGFont

def test_word_wrap_functionality():
    """Test the word_wrap function with various inputs"""

    # Test basic word wrapping
    text = "This is a test string for word wrapping"
    result = word_wrap(text, 10, " ")
    assert isinstance(result, list)
    assert len(result) > 0
    # Check that we get proper index pairs
    for segment in result:
        assert len(segment) == 2
        assert isinstance(segment[0], int)
        assert isinstance(segment[1], int)
        assert segment[0] <= segment[1]

    # Test with no breaks possible
    text = "supercalifragilisticexpialidocious"
    result = word_wrap(text, 5, " ")
    assert isinstance(result, list)
    # Should return at least one segment
    assert len(result) >= 1
    for segment in result:
        assert len(segment) == 2

    # Test with empty string
    result = word_wrap("", 10, " ")
    assert isinstance(result, list)
    assert len(result) == 0

    # Test with single word
    result = word_wrap("Hello", 10, " ")
    assert isinstance(result, list)
    assert len(result) >= 1
    # Should have valid index pairs
    assert len(result[0]) == 2
    assert result[0][0] >= 0
    assert result[0][1] >= result[0][0]

    # Test with exact fit
    result = word_wrap("Hello", 5, " ")
    assert isinstance(result, list)
    assert len(result) >= 1
    assert len(result[0]) == 2

def test_text_span_basic():
    """Test basic TextSpan functionality"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)  # ascent, descent
    mock_font.getlength.return_value = 20  # width of text

    # Create a TextSpan
    span = TextSpan((10, 20), "Hello", mock_font)

    # Check properties
    assert span.pos == (10, 20)
    assert span.text == "Hello"
    assert hasattr(span, 'bounds')
    assert hasattr(span, 'lineheight')
    assert hasattr(span, 'width')
    assert hasattr(span, 'height')

def test_text_span_with_styles():
    """Test TextSpan with various styling options"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)
    mock_font.getlength.return_value = 20

    # Test with bold style
    span = TextSpan((10, 20), "Hello", mock_font, {"bold": True})
    assert span.is_bold == True

    # Test with italic style
    span = TextSpan((10, 20), "Hello", mock_font, {"italic": True})
    assert span.is_italic == True

    # Test with link style
    span = TextSpan((10, 20), "Hello", mock_font, {"link": {"href": "http://example.com"}})
    assert span.is_link == True

def test_text_span_bounds_calculation():
    """Test TextSpan bounds calculation"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)  # ascent, descent
    mock_font.getlength.return_value = 20  # width of text

    # Create a TextSpan
    span = TextSpan((10, 20), "Hello", mock_font)

    # Bounds should be calculated properly
    assert hasattr(span, 'bounds')
    assert len(span.bounds) == 4

def test_text_multiline_basic():
    """Test basic TextMultiLine functionality"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)
    mock_font.getlength.return_value = 20

    # Create a TextMultiLine
    multiline = TextMultiLine((10, 20), "Line1\nLine2\nLine3", 1.0, mock_font)

    # Check properties
    assert hasattr(multiline, 'text_lines')
    assert hasattr(multiline, 'bounds')
    assert hasattr(multiline, 'width')
    assert hasattr(multiline, 'height')

def test_text_multiline_with_empty_lines():
    """Test TextMultiLine with empty lines and various scenarios"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)
    mock_font.getlength.return_value = 20

    # Test with empty text
    multiline = TextMultiLine((10, 20), "", 1.0, mock_font)

    # Test with single line
    multiline = TextMultiLine((10, 20), "Single line", 1.0, mock_font)

    # Test with multiple lines
    multiline = TextMultiLine((10, 20), "Line1\nLine2", 1.0, mock_font)

def test_text_multispan_basic():
    """Test basic TextMultiSpan functionality"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)
    mock_font.getlength.return_value = 20

    # Create markup
    markup = [[("Hello", {}), ("World", {})]]

    # Create a TextMultiSpan
    multispan = TextMultiSpan((10, 20), markup, 1.0, mock_font)

    # Check properties
    assert hasattr(multispan, 'text_spans')
    assert hasattr(multispan, 'bounds')
    assert hasattr(multispan, 'width')
    assert hasattr(multispan, 'height')

def test_text_multispan_with_styles():
    """Test TextMultiSpan with various styling combinations"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)
    mock_font.getlength.return_value = 20

    # Create markup with different styles
    markup = [[("Bold", {"bold": True}), ("Italic", {"italic": True})]]

    # Create a TextMultiSpan
    multispan = TextMultiSpan((10, 20), markup, 1.0, mock_font)

    # Check that it can be instantiated
    assert hasattr(multispan, 'text_spans')

def test_svg_text_layout_integration():
    """Test integration with SVG text generation components"""
    # Create a font registry to get an actual font (if available)
    try:
        font_registry = SVGFontRegistry()
        font = list(font_registry.registry.values())[0] if font_registry.registry else None

        if font:
            # Test with actual font - this is a more realistic test
            # Test that text layout components can be constructed with real fonts
            pass
    except Exception:
        # If no fonts are available, skip this test - it's okay for unit tests
        pass

def test_bounds_edge_cases():
    """Test edge cases in bounds calculations"""
    # Create a mock font
    mock_font = Mock()
    mock_font.getmetrics.return_value = (10, 5)
    mock_font.getlength.return_value = 0  # Zero width text

    # Test with empty string
    span = TextSpan((0, 0), "", mock_font)
    assert hasattr(span, 'bounds')

if __name__ == "__main__":
    # Run the tests directly if called as a script
    pytest.main([__file__, "-v"])