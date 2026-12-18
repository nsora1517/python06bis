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


def test_num() -> None:
    numeric = NumericProcessor("Numeric Processor")
    print("Testing Numeric Processor...")
    print(f" Trying to validate input '42': {numeric.validate(42)}")
    print(f" Trying to validate input 'Hello': {numeric.validate('Hello')}")

    print(" Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric.ingest("foo")
    except ProcessorError as e:
        print(f" Got exception: {e}")

    data: list[int | float] = [1, 2, 3, 4, 5]
    print(f" Processing data: {data}")
    numeric.ingest(data)

    print(" Extracting 3 values...")
    for _ in range(3):
        rank, value = numeric.output()
        print(f" Numeric value {rank}: {value}")


def test_text() -> None:
    print("Testing Text Processor...")
    text = TextProcessor("Text Processor")
    print(f" Trying to validate input '42': {text.validate(42)}")

    data = ['Hello', 'Nexus', 'World']
    print(f" Processing data: {data}")
    text.ingest(data)

    print(" Extracting 1 value...")
    rank, value = text.output()
    print(f" Text value {rank}: {value}")


def test_log() -> None:
    print("Testing Log Processor...")
    log = LogProcessor("Log Processor")
    print(f" Trying to validate input 'Hello': {log.validate('Hello')}")

    data = [{'log_level': 'NOTICE', 'log_message': 'Connection to server'},
            {'log_level': 'ERROR', 'log_message': 'Unauthorized access!!'}]
    print(f" Processing data: {data}")
    log.ingest(data)

    print(" Extracting 2 values...")
    for _ in range(2):
        rank, value = log.output()
        print(f" Log entry {rank}: {value}")


def main() -> None:
    test_num()
    print()
    test_text()
    print()
    test_log()


if __name__ == "__main__":
    print("=== Code Nexus - Data Processor ===\n")
    main()
