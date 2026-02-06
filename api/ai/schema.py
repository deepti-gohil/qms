from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class SOPSourceSpan(StrictModel):
    start: int
    end: int

class SOPMetadata(StrictModel):
    extractor: str | None = None
    page_count: int | None = None
    language: str | None = None

class SOPMinInput(StrictModel):
    name: str
    kind: Literal["text", "number", "date", "boolean", "select", "file"]
    required: bool = True
    description: str | None = None

class SOPStepAI(StrictModel):
    step_no: int
    title: str
    instruction: str
    min_inputs: list[SOPMinInput] = Field(default_factory=list)

class SOPRuleJSON(StrictModel):
    when: str
    then: str
    severity: Literal["low", "medium", "high"] = "medium"

class SOPRuleAI(StrictModel):
    rule_text: str
    rule_json: SOPRuleJSON
    confidence: float
    source_span: SOPSourceSpan

class SOPIngestionAIOutput(StrictModel):
    metadata: SOPMetadata = Field(default_factory=SOPMetadata)
    steps: list[SOPStepAI]
    rules: list[SOPRuleAI]

def to_json_dict(model_obj: Any) -> dict[str, Any]:
    if isinstance(model_obj, dict):
        return model_obj
    if hasattr(model_obj, "model_dump"):
        return model_obj.model_dump()
    if hasattr(model_obj, "dict"):
        return model_obj.dict()
    return dict(model_obj)
