from streamlit.testing.v1 import AppTest


def test_dashboard_starts_without_render_errors():
    app = AppTest.from_file("../frontend/app.py", default_timeout=10).run()

    assert not app.exception
    assert app.title[0].value == "🤖 Failure to Action Agent"
