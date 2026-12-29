from app.services.ollama_client import OllamaClient
from app.services.section_detector import detect_sections
import requests


def test_detect_sections_preserves_section_content() -> None:
    sections = detect_sections("Education\nCSE, 2026\nProjects:\nResume analyzer\nSkills\nPython")
    assert sections["education"] == ["CSE, 2026"]
    assert sections["projects"] == ["Resume analyzer"]
    assert sections["skills"] == ["Python"]


def test_ollama_failure_returns_fallback_status(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise requests.ConnectionError("Ollama is stopped")

    monkeypatch.setattr("app.services.ollama_client.requests.post", fail)
    result = OllamaClient().recommend(["Python"], ["Django"])
    assert result.text == ""
    assert "rule-based recommendations are shown" in result.status
