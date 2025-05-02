from copy import copy
from functools import WRAPPER_ASSIGNMENTS


class infix_operator:  # noqa: N801
    """A hack functions to work like an infix operator.

    This decorator exists as a convenience for interactive use.

    TODO: have a look at https://tomerfiliba.com/blog/Infix-Operators
          and https://code.activestate.com/recipes/384122-infix-operators/
          and https://stackoverflow.com/questions/19818504/how-do-i-define-my-own-prefix-and-postfix-operators-in-python

    Adapted from https://github.com/sagemath/sage/issues/6245
      and https://github.com/sagemath/sage/blob/develop/src/sage/misc/decorators.py#L180.



    EXAMPLES:

    An infix dot product operator::

        sage: @infix_operator('multiply')
        ....: def dot(a, b):
        ....:     '''Dot product.'''
        ....:     return a.dot_product(b)
        sage: u = vector([1, 2, 3])                                                     # needs sage.modules
        sage: v = vector([5, 4, 3])                                                     # needs sage.modules
        sage: u *dot* v                                                                 # needs sage.modules
        22

    An infix element-wise addition operator::

        sage: # needs sage.modules
        sage: @infix_operator('add')
        ....: def eadd(a, b):
        ....:   return a.parent([i + j for i, j in zip(a, b)])
        sage: u = vector([1, 2, 3])
        sage: v = vector([5, 4, 3])
        sage: u +eadd+ v
        (6, 6, 6)
        sage: 2*u +eadd+ v
        (7, 8, 9)

    A hack to simulate a postfix operator::

        sage: @infix_operator('or')
        ....: def thendo(a, b):
        ....:     return b(a)
        sage: x |thendo| cos |thendo| (lambda x: x^2)                                   # needs sage.symbolic
        cos(x)^2
    """

    operators = {
        "add": {"left": "__add__", "right": "__radd__"},
        "multiply": {"left": "__mul__", "right": "__rmul__"},
        "or": {"left": "__or__", "right": "__ror__"},
    }

    def __init__(self, precedence):
        """Constructs an infix_operator.

        INPUT:

        - ``precedence`` -- one of ``'add'``, ``'multiply'``, or ``'or'``
          indicating the new operator's precedence in the order of operations
        """
        self.precedence = precedence

    def __call__(self, func):
        """Returns a function which acts as an inline operator."""
        left_meth = self.operators[self.precedence]["left"]
        right_meth = self.operators[self.precedence]["right"]
        wrapper_name = func.__name__
        wrapper_members = {
            "function": staticmethod(func),
            left_meth: _infix_wrapper._left,
            right_meth: _infix_wrapper._right,
            # "_sage_src_": lambda: sage_getsource(func),
        }
        for attr in WRAPPER_ASSIGNMENTS:
            try:
                wrapper_members[attr] = getattr(func, attr)
            except AttributeError:
                pass

        wrapper = type(wrapper_name, (_infix_wrapper,), wrapper_members)

        wrapper_inst = wrapper()
        wrapper_inst.__dict__.update(getattr(func, "__dict__", {}))
        return wrapper_inst


class _infix_wrapper:
    function = None

    def __init__(self, left=None, right=None):
        """Initialize the actual infix object, with possibly a specified left and/or right operand."""
        self.left = left
        self.right = right

    def __call__(self, *args, **kwds):
        """Call the passed function."""
        return self.function(*args, **kwds)

    def _left(self, right):
        """The function for the operation on the left (e.g., __add__)."""
        if self.left is None:
            if self.right is None:
                new = copy(self)
                new.right = right
                return new
            else:
                raise SyntaxError("Infix operator already has its " "right argument")
        else:
            return self.function(self.left, right)

    def _right(self, left):
        """The function for the operation on the right (e.g., __radd__)."""
        if self.right is None:
            if self.left is None:
                new = copy(self)
                new.left = left
                return new
            else:
                raise SyntaxError("Infix operator already has its " "left argument")
        else:
            return self.function(left, self.right)
