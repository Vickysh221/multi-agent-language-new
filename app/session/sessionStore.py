from __future__ import annotations

from typing import Any

from app.session.dateKey import getDateKey


MessageHistoryStore = dict[str, dict[str, list[dict[str, Any]]]]
SessionStage = str


class SessionStore:
    def __init__(self) -> None:
        self.store: MessageHistoryStore = {}

    def makeKey(self, dateKey: str, stage: SessionStage) -> str:
        return f"{dateKey}::{stage}"

    def getHistory(
        self,
        userId: str,
        dateKey: str | None = None,
        stage: SessionStage = "daytime-capture",
    ) -> list[dict[str, Any]]:
        resolvedDateKey = dateKey or getDateKey()
        return self.store.get(userId, {}).get(self.makeKey(resolvedDateKey, stage), [])

    def appendMessage(
        self,
        userId: str,
        message: dict[str, Any],
        dateKey: str | None = None,
        stage: SessionStage = "daytime-capture",
    ) -> None:
        resolvedDateKey = dateKey or getDateKey()
        if userId not in self.store:
            self.store[userId] = {}
        key = self.makeKey(resolvedDateKey, stage)
        if key not in self.store[userId]:
            self.store[userId][key] = []
        self.store[userId][key].append(message)

    def resetUser(self, userId: str) -> None:
        self.store.pop(userId, None)

    def resetAll(self) -> None:
        self.store = {}

    def resetUserDate(self, userId: str, dateKey: str) -> None:
        if userId not in self.store:
            return
        keys = [key for key in self.store[userId] if key.startswith(f"{dateKey}::")]
        for key in keys:
            del self.store[userId][key]
        if not self.store[userId]:
            del self.store[userId]
