from __future__ import annotations

from dataclasses import dataclass

from .log_manager import LogManager

logger = LogManager.get_logger("makro_utils")


class RangedInt:
    """Manages an integer value such that it can only take a range of values from min to max-1.

    This class implements python decorator functions so that it mostly behaves like
    a standard variable except that it raises a ValueError for setting invalid values.

    A partial solution for this version was provided at https://stackoverflow.com/a/61633119
    """

    @dataclass
    class Factory:
        min: int | None
        max: int | None
        default: int | None = None
        must_be_odd: bool = False
        endpoint: bool = True

        def build(self):
            return RangedInt(self)

    def __init__(self, config: RangedInt.Factory):
        self._config = config
        self._value: int | None = None

    def __str__(self):
        return f"{self.name}({self.min},{self.max})[{self.default}]={self.value}"

    def __repr__(self):
        return self.__str__()

    # --------------------------------------------------------------
    # region Decorator Functions

    def __get__(self, instance, owner):
        if self.has_value:
            return self.value
        return self.default

    def __set__(self, instance, value):
        if isinstance(value, RangedInt):
            self._set_wrapper(instance)
            vars(instance)[self.name] = value
            return
        self.value = value

    def __set_name__(self, owner, name):
        self.name = name
        self._set_wrapper(owner)

    def _set_wrapper(self, owner):
        outer_name = f"{self.name}_var"
        wrapper = RangedInt.Wrapper(self)
        setattr(owner, outer_name, wrapper)

    # endregion Decorator Functions
    # --------------------------------------------------------------

    class Wrapper:
        """A non-data descriptor that returns this object instead of the value."""

        def __init__(self, obj: RangedInt) -> None:
            self._obj: RangedInt = obj

        def __get__(self, instance, owner) -> RangedInt:
            return self._obj

    ################################################################
    ##  Accessors and Validators
    ################################################################
    @property
    def config(self):
        return self._config

    @property
    def min(self):
        return self._config.min

    @min.setter
    def min(self, value):
        self._config.min = value

    @property
    def max(self):
        return self._config.max

    @max.setter
    def max(self, value):
        self._config.max = value

    @property
    def must_be_odd(self):
        return self._config.must_be_odd

    def only_allow_odd(self):
        self._config.must_be_odd = True
        return self

    def passes_odd_requirement(self, new_value):
        if self.must_be_odd:
            return new_value % 2 == 1
        return True

    @property
    def value(self):
        """Returns the value of this BoundInt.

        This provides a mechanism to test whether the value of this item is set.
        """
        return self.get_value()

    def get_value(self):
        return self._value

    @property
    def has_value(self):
        return self._value is not None

    @property
    def default(self):
        """Returns the default of this BoundInt.

        This provides a mechanism to test whether the default of this item is set.
        """
        return self._config.default

    @property
    def has_default(self):
        return self._config.default is not None

    @value.setter
    def value(self, new_value):
        if self._validate(new_value):
            self._value = new_value
            return
        msg = f"{self} cannot be set to {new_value}"
        logger.error(msg)
        raise ValueError(msg)

    def _validate(self, new_value):
        if new_value is None:
            return True
        max = self.max
        if not self._config.endpoint:
            max = self.max - 1
        if self.min <= new_value <= max:
            if self.passes_odd_requirement(new_value):
                return True
        return False

    def increment(self, amount=1):
        """Attempts to increment by provided amount."""
        current = self.value
        self.value = current + amount

    def decrement(self, field, amount=1):
        """Attempts to decrement by provided amount."""
        current = self.value
        self.value = current - amount

    def sample_without_replacement(
        self, disallow_current_value: bool = False, clear_previously_used=False
    ):
        """Returns a within-range sample that is different from the current value.

        This method also keeps track of previously used values and also not return those.
        """
        pass

    def sample(
        self,
        disallowed: set = None,
        disallow_current_value: bool = False,
        max_change_from_current=None,
    ):
        """Returns a within-range sample.

        If disallow_current_value is set, it is added to the disallowed set before sampling. Using
        this method without providing any arguments is akin to sampling with replacement.
        """
        pass

    def as_property(self):
        # noinspection PyTypeChecker
        return property(fget=self.get_value, fset=self.value)


INIT_PLACE_HOLDER = RangedInt.Factory(0, 100).build()
