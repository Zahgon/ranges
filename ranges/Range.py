from contextlib import suppress
import re
from ._helper import _InfiniteValue, Inf, Rangelike, RangelikeString
import ranges  # avoid circular imports by explicitly referring to ranges.RangeSet when needed
from typing import Any, TypeVar, Union


T = TypeVar('T', bound=Any)
_sentinel = object()


class Range:

    start: T
    end: T
    include_start: bool
    include_end: bool

    def __init__(self, *args: Union['Range', RangelikeString, T],
                 start: T = _sentinel, end: T = _sentinel,
                 include_start: bool = True, include_end: bool = False):
        """ __init__(self, *args)
        Constructs a new Range from `start` to `end`, or from an existing range.
        Is inclusive on the lower bound and exclusive on the upper bound by
        default, but can be made differently exclusive by setting the
        keywords `include_start` and `include_end` to `True` or `False`.

        Can be called in the fallowing ways:
        >>> Range(2, 5)  # two arguments, start and end respectively
        >>> Range('[2..5)')  # one argument, of type String - resolves to a numeric range. Use '..' or ',' as separator
        >>> Range(Range(2, 5))  # one argument, of type Range - copies the given Range
        >>> Range(start=2, end=5)  # keyword arguments specify start and end. If not given, they default to -Inf/Inf
        >>> Range()  # no arguments - infinite bounds by default

        If using the constructor `Range('[2, 5)')`, then the created range
        will be numeric. Otherwise, the Range may be of any comparable
        type - numbers, strings, datetimes, etc. The default Infinite
        bounds will safely compare with any type, even if that type would
        not normally be comparable.

        Positional arguments for `start` and `end` will take priority over
        keyword arguments for `start` and `end`, if both are present.

        Additionally, the kwargs `include_start` and `include_end` may be
        given to toggle the exclusivity of either end of the range. By
        default, `include_start = True` and `include_end = False`. If
        using the constructor `Range('[2, 5)')`, the type of bracket
        on either end indicates exclusivity - square bracket is inclusive
        and circle bracket is exclusive. This will take priority over the
        keyword arguments, if given.
        """
        start = _InfiniteValue(negative=True) if start is _sentinel else start
        end = _InfiniteValue(negative=False) if end is _sentinel else end
        self.include_start = include_start
        self.include_end = include_end
        if len(args) == 0:
            rng = None
        elif len(args) == 1:
            if not args[0] and not isinstance(args[0], Range):
                raise ValueError("Cannot take a falsey non-Range value as only positional argument")
            rng = args[0]
        else:  # len(args) >= 2:
            start = args[0]
            end = args[1]
            rng = None
        if rng is not None:
            if isinstance(rng, Range):
                self.start = rng.start
                self.end = rng.end
                self.include_start = rng.include_start
                self.include_end = rng.include_end
            elif isinstance(rng, str):
                pattern = r"(\[|\()\s*([^\s,]+)\s*(?:,|\.\.)\s*([^\s,]+)\s*(\]|\))"
                match = re.match(pattern, rng)
                try:
                    if match.group(1) == "[":
                        self.include_start = True
                    elif match.group(1) == "(":
                        self.include_start = False
                    else:
                        raise AttributeError()
                    if match.group(4) == "]":
                        self.include_end = True
                    elif match.group(4) == ")":
                        self.include_end = False
                    else:
                        raise AttributeError()
                    self.start = float(match.group(2))
                    self.end = float(match.group(3))
                    if self.start.is_integer():
                        self.start = int(self.start)
                    if self.end.is_integer():
                        self.end = int(self.end)
                except (AttributeError, IndexError):
                    raise ValueError(f"Range '{rng}' was given in wrong format. Must be like '(start, end)' " +
                                     "where () means exclusive, [] means inclusive")
                except ValueError:
                    raise ValueError("start and end must be numbers")
            else:
                raise ValueError(f"cannot construct a new Range from an object of type '{type(rng)}'")
        else:
            self.start = start
            self.end = end
        try:
            if self.start > self.end:  # start != float('-inf') and end != float('inf') and
                raise ValueError("start must be less than or equal to end")
        except TypeError as _:
            raise ValueError("start and end are not comparable types")

    def isdisjoint(self, rng: Rangelike) -> bool:
        pass

    def union(self, rng: Rangelike) -> Union[Rangelike, None]:
        pass

    def intersection(self, rng: Rangelike) -> Union[Rangelike, None]:
        pass

    def difference(self, rng: Rangelike) -> Union[Rangelike, None]:
        pass

    def symmetric_difference(self, rng: Rangelike) -> Union[Rangelike, None]:
        pass

    def complement(self) -> 'ranges.RangeSet':
        pass

    def clamp(self, value: T) -> T:
        pass

    def isempty(self) -> bool:
        pass

    def copy(self) -> 'Range':
        pass

    def length(self) -> Union[T, Any]:
        pass

    def isinfinite(self) -> bool:
        pass

    def _above_start(self, item: Union['Range', T]) -> bool:
        pass

    def _below_end(self, item: Union['Range', T]) -> bool:
        pass

    def __eq__(self, obj: Rangelike) -> bool:
        """
        Compares the start and end of this range to the other range, along with
        inclusivity at either end. Returns `True` if everything is the same, or
        `False` otherwise. If the other object is a RangeSet, uses the other object's
        __eq__() instead. Always returns False if the other object is not rangelike.

        :return: True if the given object is equal to this Range.
        """
        if isinstance(obj, ranges.RangeSet):
            return obj == self
        try:
            if not isinstance(obj, Range):
                obj = Range(obj)
            return (self.start, self.end, self.include_start, self.include_end) == \
                   (obj.start, obj.end, obj.include_start, obj.include_end)
        except (AttributeError, ValueError):
            return False

    def __lt__(self, obj: Rangelike) -> bool:
        """
        Used for ordering, not for subranging/subsetting. Compares attributes in
        the following order, returning True/False accordingly:
        1. start
        2. include_start (inclusive < exclusive)
        3. end
        4. include_end (exclusive < inclusive)

        :return: True if this range should be ordered before the given rangelike object, False otherwise
        """
        if isinstance(obj, ranges.RangeSet):
            return obj > self
        try:
            if not isinstance(obj, Range):
                obj = Range(obj)
            return (self.start, not self.include_start, self.end, self.include_end) < \
                   (obj.start, not obj.include_start, obj.end, obj.include_end)
        except (AttributeError, ValueError, TypeError):
            if isinstance(obj, Range):
                raise TypeError("'<' not supported between "
                                f"'Range({self.start.__class__.__name__}, {self.end.__class__.__name__})' and "
                                f"'Range({obj.start.__class__.__name__}, {obj.end.__class__.__name__})'")
            else:
                raise TypeError("'<' not supported between instances of "
                                f"'{self.__class__.__name__}' and '{obj.__class__.__name__}'")

    def __gt__(self, obj: Rangelike) -> bool:
        """
        Used for ordering, not for subranging/subsetting. Compares attributes in
        the following order, returning True/False accordingly:
        1. start
        2. include_start (inclusive < exclusive)
        3. end
        4. include_end (exclusive < inclusive)

        :return: True if this range should be ordered after the given rangelike object, False otherwise
        """
        if isinstance(obj, ranges.RangeSet):
            return obj < self
        try:
            if not isinstance(obj, Range):
                obj = Range(obj)
            return (self.start, not self.include_start, self.end, self.include_end) > \
                   (obj.start, not obj.include_start, obj.end, obj.include_end)
        except (AttributeError, ValueError, TypeError):
            if isinstance(obj, Range):
                raise TypeError("'<' not supported between "
                                f"'Range({self.start.__class__.__name__}, {self.end.__class__.__name__})' and "
                                f"'Range({obj.start.__class__.__name__}, {obj.end.__class__.__name__})'")
            else:
                raise TypeError("'<' not supported between instances of "
                                f"'{self.__class__.__name__}' and '{obj.__class__.__name__}'")

    def __ge__(self, obj: Rangelike) -> bool:
        """
        Used for ordering, not for subranging/subsetting. See docstrings for
        __eq__() and __gt__().

        :return: True if this range is equal to or should be ordered after the given rangelike object. False otherwise.
        """
        return self > obj or self == obj

    def __le__(self, obj: Rangelike) -> bool:
        """
        Used for ordering, not for subranging/subsetting. See docstrings for
        __eq__() and __lt__().

        :return: True if this range is equal to or should be ordered before the given rangelike object. False otherwise.
        """
        return self < obj or self == obj

    def __ne__(self, obj: Rangelike) -> bool:
        """
        See docstring for __eq__(). Returns the opposite of that.

        :return: False if this range is equal to the given rangelike object. True otherwise.
        """
        return not self == obj

    def __or__(self, other: Rangelike) -> Union[Rangelike, None]:
        """
        Equivalent to self.union(other)

        :param other: rangelike to union
        :return: a rangelike object containing both this range and the given rangelike object
        """
        return self.union(other)

    def __and__(self, other: Rangelike) -> Union[Rangelike, None]:
        """
        Equivalent to self.intersect(other)

        :param other: rangelike to intersect
        :return: a rangelike object containing the overlap between this range and the given rangelike object
        """
        return self.intersection(other)

    def __sub__(self, other: Rangelike) -> Union[Rangelike, None]:
        """
        Equivalent to self.difference(other)

        :param other: rangelike to find difference with
        :return: a rangelike object containing everything in this range but not in the given rangelike object
        """
        return self.difference(other)

    def __xor__(self, other: Rangelike) -> Union[Rangelike, None]:
        """
        Equivalent to self.symmetric_difference(other)

        :param other: rangelike to find symmetric difference with
        :return: a rangelike object containing everything in either this range or the given rangelike, but not both
        """
        return self.symmetric_difference(other)

    def __invert__(self) -> 'RangeSet':
        """
        Equivalent to self.complement()

        :return: a RangeSet containing everything that is not in this Range
        """
        return self.complement()

    def __contains__(self, item: T) -> bool:
        """
        Returns `True` if the given item is inside the bounds of this range,
        `False` if it isn't.

        If the given item isn't comparable to this object's start and end
        objects, then tries to convert the item to a Range, and returns
        `True` if it is completely contained within this range, `False`
        if it isn't.

        A Range always contains itself.

        :param item: item to check if is contained
        :return: True if the item is within the bounds of this range. False otherwise
        """
        if self == item:
            return True
        if isinstance(item, ranges.RangeSet):
            return all(rng in self for rng in item.ranges())
        else:
            try:
                return self._above_start(item) and self._below_end(item)
            except TypeError:
                with suppress(ValueError):
                    rng_item = Range(item)
                    return rng_item.start in self and rng_item.end in self
                raise TypeError(f"'{item}' is not comparable with this Range's start and end")

    def __hash__(self):
        return hash((self.start, self.end, self.include_start, self.include_end))

    def __str__(self):
        return f"{'[' if self.include_start else '('}{str(self.start)}, " \
               f"{str(self.end)}{']' if self.include_end else ')'}"

    def __repr__(self):
        return f"Range{'[' if self.include_start else '('}{repr(self.start)}, " \
               f"{repr(self.end)}{']' if self.include_end else ')'}"

    def __bool__(self) -> bool:
        """
        :return: False if this range is empty, True otherwise
        """
        return not self.isempty()
