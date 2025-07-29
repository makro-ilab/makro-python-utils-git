import inspect
import re
from types import NoneType, UnionType
from typing import get_args

convert_to_snake_regex = re.compile("((?<=[a-z0-9])[A-Z]|(?!^)[A-Z](?=[a-z]))")


def determine_class(obj) -> type:
    """Returns the class of object.

    If obj is itself a class, returns the first item from obj.mro() instead.
    """
    class_to_add = type(obj)
    if inspect.isclass(obj):
        class_to_add = obj.mro()[0]
    return class_to_add


def get_class_that_defined_method(meth):
    """Returns the class that defined the method meth.

    A hack from SO: https://stackoverflow.com/a/25959545
    """
    if inspect.ismethod(meth):
        # print("this is a method")
        for cls in inspect.getmro(meth.__self__.__class__):
            if meth.__name__ in cls.__dict__:
                return cls
    if inspect.isfunction(meth):
        # print("this is a function")
        return getattr(
            inspect.getmodule(meth),
            meth.__qualname__.split(".<locals>", 1)[0].rsplit(".", 1)[0],
            None,
        )
    # print("this is neither a function nor a method")
    return None  # not required since None would have been implicitly returned anyway


def expand_type_to_list(type, strip_none=True):
    types = []
    if strip_none:
        if isinstance(type, UnionType):
            for item in get_args(type):
                if item is not NoneType:
                    types.append(item)
    else:
        types.append(type)
    return types
