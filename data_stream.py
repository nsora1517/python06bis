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

    def name(self) -> str:
        return self._name

    def total_processed(self) -> int:
        return self._counter

    def remaining(self) -> int:
        return len(self._queue)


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
                print("DataStream error - "
                      f"Can't process element in stream: {e}")
            else:
                hit.ingest(e)

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if not self._processors:
            print("No processor found, no data")
        else:
            for p in self._processors:
                print(f"{p.name()}: total {p.total_processed()}"
                      f" items processed,"
                      f" remaining {p.remaining()} on processor")


def main() -> None:
    print("=== Code Nexus - Data Stream ===\n")

    st = DataStream()
    print("Initialize Data Stream...")
    st.print_processors_stats()

    num = NumericProcessor("Numeric Processor")
    print("\nRegistering Numeric Processor\n")
    st.register_processor(num)
    batch = ['Hello world', [3.14, -1, 2.71],
             [{'log_level': 'WARNING',
               'log_message': 'Telnet access! Use ssh instead'},
              {'log_level': 'INFO', 'log_message': 'User wil is connected'}],
             42, ['Hi', 'five']]
    print(f"Send first batch of data on stream: {batch}")
    st.process_stream(batch)
    st.print_processors_stats()

    tex = TextProcessor("Text Processor")
    log = LogProcessor("Log Processor")
    print("\nRegistering other data processors")
    print("Send the same batch again")
    st.register_processor(tex)
    st.register_processor(log)
    st.process_stream(batch)
    st.print_processors_stats()

    print("\nConsume some elements from the data processors: "
          "Numeric 3, Text 2, Log 1")
    for _ in range(3):
        num.output()
    for _ in range(2):
        tex.output()
    log.output()
    st.print_processors_stats()


if __name__ == "__main__":
    main()
