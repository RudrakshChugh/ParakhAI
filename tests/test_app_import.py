def test_fastapi_app_imports():
    from backend.app.main import app
    assert app.title
