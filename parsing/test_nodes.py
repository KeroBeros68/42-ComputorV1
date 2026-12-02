"""Unit tests of the AST nodes: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from parsing import Node, Number, Var, Neg, BinOp, Add, Sub, Mul, Pow, Equation


###############################################################################
#                                    TESTS                                    #
###############################################################################

########################### EQUALITY ###########################

class TestEquality(unittest.TestCase):
    """Nodes are compared by content, not by identity."""

    def test_var_equals_var(self):
        self.assertEqual(Var(), Var())

    def test_numbers_with_same_value_are_equal(self):
        self.assertEqual(Number(2.0), Number(2.0))

    def test_numbers_with_different_values_are_not_equal(self):
        self.assertNotEqual(Number(2.0), Number(3.0))

    def test_number_is_not_var(self):
        self.assertNotEqual(Number(1.0), Var())

    def test_identical_trees_are_equal(self):
        self.assertEqual(
            Neg(Pow(Add(Var(), Number(1.0)), Number(2.0))),
            Neg(Pow(Add(Var(), Number(1.0)), Number(2.0))),
        )

    def test_different_operations_with_same_children_are_not_equal(self):
        self.assertNotEqual(Add(Var(), Var()), Mul(Var(), Var()))
        self.assertNotEqual(Sub(Var(), Number(1.0)), Pow(Var(), Number(1.0)))

    def test_neg_is_not_its_operand(self):
        self.assertNotEqual(Neg(Var()), Var())


######################### CHILD ORDER ##########################

class TestChildOrder(unittest.TestCase):
    """Positional arguments fill left_child, then right_child."""

    def test_positional_args_fill_left_then_right(self):
        node = Sub(Number(1.0), Var())
        self.assertEqual(node.left_child, Number(1.0))
        self.assertEqual(node.right_child, Var())

    def test_sub_order_matters(self):
        # 1 - X is not X - 1
        self.assertNotEqual(Sub(Number(1.0), Var()), Sub(Var(), Number(1.0)))

    def test_pow_order_matters(self):
        # X^2 is not 2^X
        self.assertNotEqual(Pow(Var(), Number(2.0)), Pow(Number(2.0), Var()))

    def test_equation_sides_order(self):
        eq = Equation(Var(), Number(0.0))
        self.assertEqual(eq.left_child, Var())
        self.assertEqual(eq.right_child, Number(0.0))


########################## HIERARCHY ###########################

class TestHierarchy(unittest.TestCase):
    """Inheritance between the node classes."""

    def test_all_nodes_are_nodes(self):
        for node in (Number(1.0), Var(), Neg(Var()), Add(Var(), Var()),
                     Equation(Var(), Var())):
            self.assertIsInstance(node, Node)

    def test_binary_operations_are_binops(self):
        for cls in (Add, Sub, Mul, Pow):
            self.assertIsInstance(cls(Var(), Var()), BinOp)

    def test_equation_is_not_a_binop(self):
        # an equation is not an operation the reduction can compute
        self.assertNotIsInstance(Equation(Var(), Var()), BinOp)


############################# REPR #############################

class TestRepr(unittest.TestCase):
    """Nodes print as a readable tree."""

    def test_repr_is_readable(self):
        self.assertEqual(
            repr(Neg(Pow(Var(), Number(2.0)))),
            "Neg(operand=Pow(left_child=Var(), "
            "right_child=Number(value=2.0)))",
        )

    def test_repr_uses_subclass_name(self):
        self.assertTrue(repr(Add(Var(), Var())).startswith("Add("))


if __name__ == "__main__":
    unittest.main()
