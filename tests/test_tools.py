from __future__ import annotations

import pytest
from bit_01.tools import show_chart, show_decision
from bit_01.tools.math_tool import solve_math

def test_show_chart():
    res = show_chart("Test Chart", ["A", "B"], [{"data": [1, 2]}], type="bar")
    assert res["shown"] is True
    assert "_ui" in res
    assert res["_ui"][0]["kind"] == "chart"
    assert res["_ui"][0]["payload"]["title"] == "Test Chart"

def test_show_decision_bounds():
    res = show_decision(
        question="Should I proceed?",
        recommendation="Yes",
        confidence=150,  # Should clamp to 100
        pros=["Great speed"],
        cons=["Effort needed"]
    )
    assert res["shown"] is True
    assert res["_ui"][0]["payload"]["confidence"] == 100

def test_solve_math_integration():
    res = solve_math("x**2", operation="integrate", variable="x")
    assert "error" not in res
    assert "x**3/3" in res["result"] or "x^3" in res.get("latex", "")
