import inspect
import re

convert_to_snake_regex = re.compile("((?<=[a-z0-9])[A-Z]|(?!^)[A-Z](?=[a-z]))")


def determine_class(obj) -> type:
    """Returns the class of object.

    If obj is itself a class, returns the first item from obj.mro() instead.
    """
    class_to_add = type(obj)
    if inspect.isclass(obj):
        class_to_add = obj.mro()[0]
    return class_to_add
