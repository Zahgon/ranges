from contextlib import suppress
from operator import is_
from ._helper import _UnhashableFriendlyDict, _LinkedList, _is_iterable_non_string, Rangelike
from .Range import Range
from .RangeSet import RangeSet
from typing import Iterable, Union, Any, TypeVar, List, Tuple, Dict, Tuple

T = TypeVar('T', bound=Any)
V = TypeVar('V', bound=Any)


class RangeDict:
    _sentinel = object()

    def __init__(self, iterable: Union['RangeDict', Dict[Rangelike, V], Iterable[Tuple[Rangelike, V]]] = _sentinel,
                 *, identity=False):
        """ __init__(iterable, *, identity=False)
        Initialize a new RangeDict from the given iterable. The given iterable
        may be either a RangeDict (in which case, a copy will be created),
        a regular dict with all keys able to be converted to Ranges, or an
        iterable of 2-tuples (range, value).

        If the argument `identity=True` is given, the RangeDict will use `is` instead
        of `==` when it compares multiple rangekeys with the same associated value to
        possibly merge them.

        :param iterable: Optionally, an iterable from which to source keys - either a RangeDict, a regular dict
            with Rangelike objects as keys, or an iterable of (range, value) tuples.
        :param identity: optionally, a toggle to use identity instead of equality when determining key-value
            similarity. By default, uses equality, but will use identity instead if True is passed.
        """
        self._values = _UnhashableFriendlyDict()
        if identity:
            self._values._operator = is_
        if iterable is RangeDict._sentinel:
            self._rangesets = _LinkedList()
        elif isinstance(iterable, RangeDict):
            self._values.update({val: rngsets[:] for val, rngsets in iterable._values.items()})
            self._rangesets = _LinkedList([rngset.copy() for rngset in iterable._rangesets])
        elif isinstance(iterable, dict):
            self._rangesets = _LinkedList()
            for rng, val in iterable.items():
                if _is_iterable_non_string(rng):
                    for r in rng:
                        self.add(r, val)
                else:
                    self.add(rng, val)
        else:
            try:
                assert(_is_iterable_non_string(iterable))  # creative method of avoiding code reuse!
                self._rangesets = _LinkedList()
                for rng, val in iterable:
                    if _is_iterable_non_string(rng):
                        for r in rng:
                            self.add(r, val)
                    else:
                        self.add(rng, val)
            except (TypeError, ValueError, AssertionError):
                raise ValueError("Expected a dict, RangeDict, or iterable of 2-tuples")
        self._values[RangeDict._sentinel] = []
        self.popempty()

    def add(self, rng: Rangelike, value: V) -> None:
        pass

    def adddefault(self, rng: Rangelike, value: V) -> None:
        pass

    def update(self, iterable: Union['RangeDict', Dict[Rangelike, V], Iterable[Tuple[Rangelike, V]]]) -> None:
        pass

    def getitem(self, item: T) -> Tuple[List[RangeSet], RangeSet, Range, V]:
        pass

    def getrangesets(self, item: T) -> List[RangeSet]:
        pass

    def getrangeset(self, item: T) -> RangeSet:
        pass

    def getrange(self, item: T) -> Range:
        pass

    def get(self, item: T, default: Any = _sentinel) -> Union[V, Any]:
        pass

    def getoverlapitems(self, rng: Rangelike) -> List[Tuple[List[RangeSet], RangeSet, V]]:
        pass

    def getoverlap(self, rng: Rangelike) -> List[V]:
        pass

    def getoverlapranges(self, rng: Rangelike) -> List[RangeSet]:
        pass

    def getoverlaprangesets(self, rng: Rangelike) -> List[List[RangeSet]]:
        pass

    def getvalue(self, value: V) -> List[RangeSet]:
        pass

    def set(self, item: T, new_value: V) -> V:
        pass

    def setvalue(self, old_value: V, new_value: V) -> None:
        pass

    def popitem(self, item: T) -> Tuple[List[RangeSet], RangeSet, Range, V]:
        pass

    def poprangesets(self, item: T) -> List[RangeSet]:
        pass

    def poprangeset(self, item: T) -> RangeSet:
        pass

    def poprange(self, item: T) -> Range:
        pass

    def pop(self, item: T, default: Any = _sentinel) -> Union[V, Any]:
        pass

    def popvalue(self, value: V) -> List[RangeSet]:
        pass

    def popempty(self) -> None:
        pass

    def remove(self, rng: Rangelike):
        pass

    def isempty(self) -> bool:
        pass

    def ranges(self) -> List[RangeSet]:
        pass

    def values(self) -> List[V]:
        pass

    def items(self) -> List[Tuple[Any, Any]]:
        pass

    def clear(self) -> None:
        pass

    def copy(self) -> 'RangeDict':
        pass

    def _sort_ranges(self) -> None:
        pass

    def _coalesce_infinite_ranges(self) -> None:
        pass

    def __setitem__(self, key: Rangelike, value: V):
        """
        Equivalent to :func:`~RangeDict.add`.
        """
        self.add(key, value)

    def __getitem__(self, item: T):
        """
        Equivalent to :func:`~RangeDict.get`. If `item` is a range, then this will only
        return a corresponding value if `item` is completely contained by one
        of this RangeDict's rangekeys. To get values corresponding to all
        overlapping ranges, use `.getoverlap(item)` instead.
        """
        return self.get(item)

    def __contains__(self, item: T):
        """
        :return: True if the given item corresponds to any single value in this RangeDict, False otherwise
        """
        sentinel2 = object()
        return not (self.get(item, sentinel2) is sentinel2)

    def __len__(self) -> int:
        """
        Returns the number of values, not the number of unique Ranges,
        since determining how to count Ranges is Hard

        :return: the number of unique values contained in this RangeDict
        """
        return len(self._values)

    def __eq__(self, other: 'RangeDict') -> bool:
        """
        Tests whether this RangeDict is equal to the given RangeDict (has the same keys and values).
        Note that this always tests equality for values, not identity, regardless of whether this
        RangeDict was constructed in 'strict' mode.

        :param other: RangeDict to compare against
        :return: True if this RangeDict is equal to the given RangeDict, False otherwise
        """
        return isinstance(other, RangeDict) and self._values == other._values  # and self._rangesets == other._rangesets

    def __ne__(self, other: 'RangeDict') -> bool:
        """
        :param other: RangeDict to compare against
        :return: False if this RangeDict is equal to the given RangeDict, True otherwise
        """
        return not self.__eq__(other)

    def __bool__(self) -> bool:
        """
        :return: False if this RangeDict is empty, True otherwise
        """
        return not self.isempty()

    def __str__(self):
        return f"""{{{
            ', '.join(
                f"{{{', '.join(str(rng) for rngset in rngsets for rng in rngset)}}}: {value}"
                for value, rngsets in self._values.items()
            )
        }}}"""

    def __repr__(self):
        return f"""RangeDict{{{
        ', '.join(
            f"RangeSet{{{', '.join(repr(rng) for rngset in rngsets for rng in rngset)}}}: {repr(value)}"
            for value, rngsets in self._values.items()
        )
        }}}"""
