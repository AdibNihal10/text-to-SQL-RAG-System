from typing import Any
from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class AnomalyFlag(BaseModel):
    severity: str  # "warning" | "critical"
    message: str


class QueryResponse(BaseModel):
    question: str
    sql_queries: list[str]
    columns: list[str]
    rows: list[list[Any]]
    answer: str
    anomalies: list[AnomalyFlag] = []


class TimelineEvent(BaseModel):
    date: str
    event_type: str
    title: str
    details: dict[str, Any]


class TimelineResponse(BaseModel):
    patient_name: str
    patient_info: dict[str, Any]
    events: list[TimelineEvent]
