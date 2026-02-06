from __future__ import annotations

from typing import Any, Type

from pydantic import BaseModel

from ai.prompt_registry import load_prompt
from ai.provider_factory import get_ai_provider


def run_structured_prompt(
    *,
    prompt_filename: str,
    variables: dict[str, Any],
    output_model: Type[BaseModel],
) -> dict:
    """
    Single generic API for the entire product.

    Future modules:
      - add a new YAML prompt file
      - add a new Pydantic output model
      - call this function
    No other code changes required.
    """
    prompt = load_prompt(filename=prompt_filename)
    provider = get_ai_provider()
    return provider.invoke_structured(
        prompt=prompt,
        variables=variables,
        output_model=output_model,
    )
