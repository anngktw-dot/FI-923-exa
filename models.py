from dataclasses import dataclass


@dataclass(frozen=True)
class RequestId:
    value: str


@dataclass
class Request:
    id: RequestId
    title: str
    status: str = 'pending'
