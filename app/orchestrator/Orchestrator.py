from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Protocol


class DaytimeCaptureAgentProtocol(Protocol):
    def generateResponse(
        self,
        user: dict[str, Any],
        message: dict[str, Any],
        optimizeOnly: bool = False,
        conversationHistory: list[dict[str, Any]] | None = None,
        personaIdFromRequest: str | None = None,
    ) -> Any: ...


class RitualStage(dict):
    stage: str
    timestamp: datetime


class Orchestrator:
    def __init__(
        self,
        openaiApiKey: str = "",
        ollamaBaseUrl: str = "http://localhost:11434/api",
        ollamaModel: str = "llama3",
        daytimeCaptureAgent: DaytimeCaptureAgentProtocol | None = None,
        nightWrapupAgent: Any | None = None,
        knowledgeAgent: Any | None = None,
        acquisitionAgent: Any | None = None,
        diaryAgent: Any | None = None,
        grammarTeachingOrchestrator: Any | None = None,
    ) -> None:
        self.openaiApiKey = openaiApiKey
        self.ollamaBaseUrl = ollamaBaseUrl
        self.ollamaModel = ollamaModel
        self.daytimeCaptureAgent = daytimeCaptureAgent
        self.nightWrapupAgent = nightWrapupAgent
        self.knowledgeAgent = knowledgeAgent
        self.acquisitionAgent = acquisitionAgent
        self.diaryAgent = diaryAgent
        self.grammarTeachingOrchestrator = grammarTeachingOrchestrator
        self.currentStage = self.determineCurrentStage()

    def determineCurrentStage(self) -> RitualStage:
        hour = datetime.now(UTC).hour
        if 6 <= hour < 12:
            return RitualStage(stage="morning-recall", timestamp=datetime.now(UTC))
        if 12 <= hour < 20:
            return RitualStage(stage="daytime-capture", timestamp=datetime.now(UTC))
        return RitualStage(stage="night-wrapup", timestamp=datetime.now(UTC))

    def handleUserMessage(
        self,
        user: dict[str, Any],
        message: dict[str, Any],
        recentSRSItems: list[dict[str, Any]] | None = None,
        messageHistory: list[dict[str, Any]] | None = None,
        optimizeOnly: bool = False,
        selectedMode: str | None = None,
        personaId: str | None = None,
        optimizationKind: str = "vocabulary",
    ) -> dict[str, Any]:
        messageHistory = messageHistory or []

        if self.currentStage["stage"] == "daytime-capture":
            if self.daytimeCaptureAgent is None:
                raise RuntimeError(
                    "DaytimeCaptureAgent is required for daytime-capture branch."
                )
            captureResult = self.daytimeCaptureAgent.generateResponse(
                user,
                message,
                optimizeOnly,
                messageHistory,
                personaId,
            )
            response = (
                captureResult.get("message")
                if isinstance(captureResult, dict)
                else getattr(captureResult, "message", captureResult)
            )
            return {
                "response": response,
                "acquisitionCard": None,
                "knowledgeInsight": None,
                "dailySummary": None,
                "grammarDecision": None,
            }

        raise RuntimeError(
            f"Stage '{self.currentStage['stage']}' is not implemented in Batch A. "
            "Only 'daytime-capture' may execute in this slice."
        )

    def updateStage(self) -> None:
        self.currentStage = self.determineCurrentStage()

    def setStage(self, stage: str) -> None:
        self.currentStage = RitualStage(stage=stage, timestamp=datetime.now(UTC))

    def getCurrentStage(self) -> RitualStage:
        return self.currentStage

    def getDaytimeCaptureAgent(self) -> DaytimeCaptureAgentProtocol | None:
        return self.daytimeCaptureAgent
