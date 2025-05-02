from .class_property import classproperty


class NamespaceConfig:
    """Collects a set of configurations into a namespace and enables using object attributes
    instead of constantly having to access config values using dict [] accessors.
    """

    ROOT_NAMESPACE = None  # type: 'NamespaceConfig'

    def __init__(self, namespace: str, parent: "NamespaceConfig" = None, is_root=False):
        self._namespace = namespace
        self._parent = parent  # type: NamespaceConfig
        if is_root:
            self._parent = self
        elif self.parent is None:
            self.root.add_child(self)
        self._children = set()  # type: set[NamespaceConfig]

    @classproperty
    def root(self):
        if NamespaceConfig.ROOT_NAMESPACE is None:
            NamespaceConfig.ROOT_NAMESPACE = NamespaceConfig("", is_root=True)
        return NamespaceConfig.ROOT_NAMESPACE

    @property
    def namespace(self):
        return self._namespace

    @property
    def parent(self):
        return self._parent

    @property
    def children(self):
        return self._children

    def add_child(self, child: "NamespaceConfig"):
        parent = self
        if isinstance(child, NamespaceConfig):
            child._parent = self
            setattr(parent, child.namespace, child)
            self._children.add(child)
            return child

        print("Error: attempting to add a child that is not a NamespaceConfig object")
        return None

    def update_or_insert_child(self, child: "NamespaceConfig"):
        parent = self
        child_namespace = child.namespace
        if hasattr(parent, child_namespace):
            existing_child = getattr(parent, child_namespace)
            existing_child.insert_fields(child)
        else:
            parent.add_child(child)

    def insert_fields(self, new_contents: "NamespaceConfig"):
        existing = self
        for member in existing.__dict__:
            if hasattr(new_contents, member):
                new_value = getattr(new_contents, member)
                if isinstance(new_value, NamespaceConfig):
                    existing_member = getattr(existing, member)
                    existing_member.update_or_insert_child(new_value)
                else:
                    setattr(existing, member, new_value)

    def read_from_file(self, filename):
        pass

    def convert_from_dict(self, config_dict: dict):
        """A handy way to convert a dictionary into a python object.
        Adapted from https://alexandra-zaharia.github.io/posts/python-configuration-and-dataclasses/
        """
        if not isinstance(config_dict, dict):
            raise TypeError(f"dict expected, found {type(config_dict).__name__}")

        self._raw = config_dict
        for key, value in self._raw.items():
            setattr(self, key, value)

    def convert_from_configparser(self, conf):
        """A handy way to convert configparser object into a python object.
        See https://alexandra-zaharia.github.io/posts/python-configuration-and-dataclasses/
        """
        import configparser

        if not isinstance(conf, configparser.ConfigParser):
            raise TypeError(f"ConfigParser expected, found {type(conf).__name__}")

        self._raw = conf
        for key, value in self._raw.items():
            # noinspection PyTypeChecker
            setattr(self, key, dict(value.items()))
