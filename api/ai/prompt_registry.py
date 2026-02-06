import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class PromptSpec:
    prompt_id: str  # from YAML `version` (or filename fallback)
    system_instructions: str
    user_template: str
    notes: str | None
    output_schema: dict[str, Any]
    prompt_hash: str


def _prompts_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "prompts"


def load_prompt(*, filename: str) -> PromptSpec:
    """
    Generic YAML prompt loader.
    - No static registry
    - No output model binding
    - No SOP imports
    """
    prompt_path = _prompts_dir() / filename
    payload = yaml.safe_load(prompt_path.read_text(encoding="utf-8"))

    prompt_id = payload.get("version") or payload.get("id") or filename

    system_instructions = payload["system_instructions"]
    user_template = payload.get("user_template")
    if not user_template:
        raise ValueError(f"Prompt file {filename} is missing user_template.")

    notes = payload.get("notes")
    output_schema = payload.get("output_schema") or {}

    canonical = json.dumps(
        {
            "prompt_id": prompt_id,
            "system_instructions": system_instructions,
            "user_template": user_template,
            "notes": notes,
            "output_schema": output_schema,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    prompt_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    return PromptSpec(
        prompt_id=prompt_id,
        system_instructions=system_instructions,
        user_template=user_template,
        notes=notes,
        output_schema=output_schema,
        prompt_hash=prompt_hash,
    )
