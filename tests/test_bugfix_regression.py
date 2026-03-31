import pytest
from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


class TestBugfixFrontend:
    """Testes de regressão para bugs de frontend."""

    def test_bug01_favicon_no_404(self):
        """BUG-01: Favicon inline SVG deve ser servido via link rel icon."""
        response = client.get("/")
        assert response.status_code == 200
        assert 'rel="icon"' in response.text
        assert "data:image/svg+xml" in response.text

    def test_bug04_delete_button_has_aria_label(self):
        """BUG-04: Botão excluir deve ter aria-label para screen readers."""
        with open("static/js/app.js", "r") as f:
            js = f.read()
        assert 'aria-label="Excluir produto"' in js


class TestBug02FocusVisibleCSS:
    """Testes de regressão para BUG-02: Focus visible em elementos interativos."""

    def test_css_file_has_focus_visible_primary_btn(self):
        """BUG-02: CSS deve conter focus-visible para .primary-btn."""
        with open("static/css/style.css", "r") as f:
            css = f.read()
        assert ".primary-btn:focus-visible" in css

    def test_css_file_has_focus_visible_delete_btn(self):
        """BUG-02: CSS deve conter focus-visible para .delete-btn."""
        with open("static/css/style.css", "r") as f:
            css = f.read()
        assert ".delete-btn:focus-visible" in css

    def test_css_file_has_focus_visible_action_link(self):
        """BUG-02: CSS deve conter focus-visible para .action-link."""
        with open("static/css/style.css", "r") as f:
            css = f.read()
        assert ".action-link:focus-visible" in css

    def test_focus_visible_has_outline(self):
        """BUG-02: Focus visible deve definir outline visível."""
        with open("static/css/style.css", "r") as f:
            css = f.read()
        assert "outline:" in css
        assert "focus-visible" in css
