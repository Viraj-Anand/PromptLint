import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    "module",
    ["promptlint.aggregators.base", "promptlint.cli.main", "promptlint.cli"],
)
def test_fresh_import_has_no_circular_import(module):
    result = subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
