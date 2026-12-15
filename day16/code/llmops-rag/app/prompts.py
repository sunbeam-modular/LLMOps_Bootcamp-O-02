"""Prompt registry loader: prompts live in Git as versioned YAML files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

REQUIRED = ("name", "version", "template")


@dataclass(frozen=True)
class Prompt:
    name: str
    version: str
    template: str
    owner: str = ""
    description: str = ""

    def render(self, **kwargs: str) -> str:
        return self.template.format(**kwargs).strip()


class PromptRegistry:
    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self._prompts: dict[tuple[str, str], Prompt] = {}
        self.reload()

    def reload(self) -> None:
        self._prompts.clear()
        for path in sorted(self.directory.glob("*.yaml")):
            data = yaml.safe_load(path.read_text()) or {}
            missing = [k for k in REQUIRED if k not in data]
            if missing:
                raise ValueError(f"{path.name}: missing required fields {missing}")
            prompt = Prompt(
                name=data["name"],
                version=str(data["version"]),
                template=data["template"],
                owner=data.get("owner", ""),
                description=data.get("description", ""),
            )
            self._prompts[(prompt.name, prompt.version)] = prompt

    def get(self, name: str, version: str) -> Prompt:
        try:
            return self._prompts[(name, version)]
        except KeyError as exc:
            raise KeyError(f"prompt {name}:{version} not found in {self.directory}") from exc

    def list(self) -> list[dict[str, str]]:
        return [
            {"name": p.name, "version": p.version, "owner": p.owner, "description": p.description}
            for p in self._prompts.values()
        ]
