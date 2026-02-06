from typing import Any, Type

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from ai.prompt_registry import PromptSpec
from ai.schema import to_json_dict


class LangChainOpenAIProvider:
    def __init__(self, model: str, temperature: float = 0) -> None:
        self.model = model
        self.temperature = temperature
        try:
            self.llm = ChatOpenAI(model=self.model, temperature=self.temperature)
        except Exception:
            self.llm = None

    def invoke_structured(
        self,
        *,
        prompt: PromptSpec,
        variables: dict[str, Any],
        output_model: Type[BaseModel],
    ) -> dict:
        """
        Generic structured invocation.
        Provider is unchangeable for any new prompt:
        - prompt chosen at runtime
        - output model provided by caller (domain module)
        """
        chain_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", prompt.system_instructions),
                ("user", prompt.user_template),
            ]
        )

        llm = self.llm
        if llm is None:
            llm = ChatOpenAI(model=self.model, temperature=self.temperature)
            self.llm = llm

        structured_llm = llm.with_structured_output(output_model)
        parsed = (chain_prompt | structured_llm).invoke(variables)

        parsed_dict = to_json_dict(parsed)
        return {
            "ai_raw_json": parsed_dict,
            "parsed": parsed_dict,
            "meta": {
                "provider": "openai",
                "model": self.model,
                "temperature": self.temperature, 
                "prompt_id": prompt.prompt_id,
                "prompt_hash": prompt.prompt_hash,
                "output_model": output_model.__name__,
            },
        }
