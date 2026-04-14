from pydantic import BaseModel, Field


class ChatRoundRequest(BaseModel):
    message: str = Field(..., min_length=1, description="The learner's latest message.")


class Reflection(BaseModel):
    conversationAlive: bool
    languageGainOccurred: bool


class ChatRoundResponse(BaseModel):
    user: str
    daycapture: str
    knowledge: str | None
    daycapture_followup: str | None
    reflection: Reflection


class DaycaptureOutput(BaseModel):
    reply: str = Field(..., description="A short natural reply to the learner.")


class KnowledgeOutput(BaseModel):
    should_intervene: bool = Field(
        ..., description="Whether Knowledge should speak this turn."
    )
    knowledge: str | None = Field(
        ..., description="A compact intervention, or null if Knowledge stays silent."
    )


class DaycaptureFollowupOutput(BaseModel):
    followup: str | None = Field(
        ..., description="A short follow-up to return to conversation, or null."
    )


class PromptBundle(BaseModel):
    daycapture: str
    knowledge: str
