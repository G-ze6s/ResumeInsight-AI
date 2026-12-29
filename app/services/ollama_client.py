"""Optional Ollama integration for locally phrased career recommendations."""

from dataclasses import dataclass
from typing import Iterable

import requests


@dataclass(frozen=True)
class OllamaResult:
    text: str
    status: str


class OllamaClient:
    """Ask a local Ollama model for concise advice using minimized evidence."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model: str = "llama3.2:3b",
        timeout_seconds: float = 90.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    def recommend(self, matched_skills: Iterable[str], missing_skills: Iterable[str]) -> OllamaResult:
        matched = sorted(set(matched_skills))
        missing = sorted(set(missing_skills))
        prompt = (
            "You are a cautious career coach. Use only these facts. Do not invent candidate experience, "
            "credentials, or skills. Clearly say missing skills are missing resume evidence, unless the "
            "candidate explicitly disclaimed them. Suggest truthful resume edits only for matched skills. "
            "Offer at most three short, practical next steps.\n"
            f"Skills supported by resume text: {', '.join(matched) or 'none detected'}\n"
            f"Job skills not evidenced in resume: {', '.join(missing) or 'none detected'}\n"
            "Return plain text bullets."
        )
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            answer = response.json().get("response", "").strip()
            if not answer:
                return OllamaResult("", "Ollama returned an empty response; rule-based recommendations are shown.")
            return OllamaResult(answer, f"Generated locally with Ollama model {self.model}.")
        except (requests.RequestException, ValueError) as exc:
            return OllamaResult("", f"Ollama unavailable ({exc.__class__.__name__}); rule-based recommendations are shown.")
