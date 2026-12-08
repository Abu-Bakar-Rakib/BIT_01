from __future__ import annotations

import pytest
from starlette.testclient import TestClient
from bit_01.server import app

client = TestClient(app)

def test_index_route():
    response = client.get("/")
    assert response.status_code == 200
    assert "BIT 01" in response.text or "<!DOCTYPE html>" in response.text

def test_static_asset():
    response = client.get("/static/style.css")
    assert response.status_code == 200

def test_notebook_not_found():
    response = client.get("/files/notebooks/nonexistent_file_12345.ipynb")
    assert response.status_code == 404
