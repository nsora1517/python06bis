#! /usr/bin/env python3
import abc
from typing import Any


class ProcessorError(Exception):
    """このデータプロセッサ由来のエラーの基底。"""


class InvalidDataError(ProcessorError):
    """ingest が受け付けられないデータを渡された。"""


class NoDataError(ProcessorError):
    """取り出せるデータがない。"""


class DataProcessor(abc.ABC):

    def __init__(self, name: str) -> None:
        self._name = name
        self._queue: list[tuple[int, str]] = []
        self._counter: int = 0

    @abc.abstractmethod
    def validate(self, data: Any) -> bool:
        ...

    @abc.abstractmethod
    def ingest(self, data: Any) -> None:
        ...

    def output(self) -> tuple[int, str]:
        if not self._queue:
            raise NoDataError(f"{self._name} has no data to output")
        return self._queue.pop(0)

    def _store(self, string: str) -> None:
        self._queue.append((self._counter, string))
        self._counter += 1


class NumericProcessor(DataProcessor):

    def _is_numeric(self, value: Any) -> bool:
        if isinstance(value, bool):
            return False
        return isinstance(value, (int, float))

    def validate(self, data: Any) -> bool:
        if self._is_numeric(data):
            return True
        if isinstance(data, list):
            return all(self._is_numeric(x) for x in data)
        return False

    def ingest(self, data: int | float | list[int | float]) -> None:
        if self.validate(data) is False:
            raise InvalidDataError("Improper numeric data")
        items = data if isinstance(data, list) else [data]
        for x in items:
            self._store(str(x))


class TextProcessor(DataProcessor):

    def _is_text(self, value: Any) -> bool:
        return isinstance(value, str)

    def validate(self, data: Any) -> bool:
        if self._is_text(data):
            return True
        if isinstance(data, list):
            return all(self._is_text(x) for x in data)
        return False

    def ingest(self, data: str | list[str]) -> None:
        if self.validate(data) is False:
            raise InvalidDataError("Improper text data")
        items = data if isinstance(data, list) else [data]
        for x in items:
            self._store(str(x))


class LogProcessor(DataProcessor):

    def _is_log(self, value: Any) -> bool:
        return isinstance(value, dict) and all(
            isinstance(k, str) and isinstance(v, str) for k, v in value.items()
            )

    def validate(self, data: Any) -> bool:
        if self._is_log(data):
            return True
        if isinstance(data, list):
            return all(self._is_log(x) for x in data)
        return False

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if self.validate(data) is False:
            raise InvalidDataError("Improper log data")
        items = data if isinstance(data, list) else [data]
        for x in items:
            self._store(': '.join(x.values()))


class DataStream:
    def __init__(self) -> None:
        self._processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self._processors.append(proc)

    def process_stream(self, stream: list[Any]) -> None:
        for e in stream:
            hit = next((p for p in self._processors if p.validate(e)), None)
            if hit is None:
                print(f"DataStream error - Can't process element in stream: {e}")
            else:
                hit.ingest(e)

    def name(self) -> str:
        return self._name

    def total_processed(self) -> int:
        return self._counter

    def remaining
    def print_processor(self) -> None:



if __name__ == "__main__":
    print("=== Code Nexus - Data Stream ===\n")
