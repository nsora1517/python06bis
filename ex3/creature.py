"""Creature abstract base class and its concrete entities."""

import abc


# TODO: class Creature(abc.ABC)
#   __init__(name, type)  /  @abstractmethod attack()  /  describe()
# TODO: class Flameling(Creature)
# TODO: class Pyrodon(Creature)
class Creature(abc.ABC):

    def __init__(self, name: str, type: str) -> None:
        self._name = name
        self._type = type

    @abc.abstractmethod
    def attack(self) -> str:
        ...

    def describe(self) -> str:
        return f"{self._name} is a {self._type} type Creature"
