def test_application_imports_and_registers_health_route():
    from app.main import app

    paths = {route.path for route in app.routes}
    assert "/health" in paths
    assert "/health/database" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/stocks" in paths
    assert "/api/v1/watchlists" in paths
    assert "/api/v1/market/{symbol}/bars" in paths
    assert "/api/v1/indicators/{symbol}" in paths
