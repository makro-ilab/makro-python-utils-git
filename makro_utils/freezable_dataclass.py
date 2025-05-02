from dataclasses import dataclass

from .log_manager import LogManager

logger = LogManager.get_logger("makro_utils")


@dataclass
class FreezableDataclass:
    """Implements a data class that can be frozen to disallow new attributes.

    This custom class is intended to disallow new members but also catch situations
    where someone tries to add new members or inadvertently accesses (perhaps through a type)
    a field that doesn't exist.

    Thus, this concept of frozen differs from the dataclass initializer called frozen,
    which but that disallows _assignment_ to existing members.  Both could be enabled, if desired.
    """

    frozen: bool = False

    def __post_init__(self):
        logger.debug("Freezing class {self}")
        self.freeze()

    def __setattr__(self, key, value):
        missing_attr = not hasattr(self, key)
        missing_property = not hasattr(type(self), key)
        if self.frozen and missing_attr and missing_property:
            msg = f"{self} is frozen and cannot accept new member '{key}'"
            logger.debug(msg)
            raise AttributeError(msg)
        object.__setattr__(self, key, value)

    def freeze(self):
        self.frozen = True
