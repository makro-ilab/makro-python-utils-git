class classproperty(property):
    """A bit of a hacky way to create class properties.

    Borrowed from https://stackoverflow.com/a/7864317

    # TODO consider doing this the same way as matplotlib._api
    """

    # noinspection PyMethodOverriding
    def __get__(self, cls, owner):
        return classmethod(self.fget).__get__(None, owner)()
