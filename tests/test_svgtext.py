
import os
from pathlib import Path
current_dir = Path(__file__).parent
import pytest

from svgtext.core import SVGViewBox
from test_svgtext_fixtures import (flower_grid, gielis_grid)

def test_fgrid_is_SVGViewBox(flower_grid):
    assert isinstance(flower_grid, SVGViewBox)

def test_ggrid_is_SVGViewBox(gielis_grid):
    assert isinstance(gielis_grid, SVGViewBox)
