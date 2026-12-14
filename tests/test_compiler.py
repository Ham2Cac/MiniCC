import unittest
from minicc.__main__ import compile_c


class CompilerTests(unittest.TestCase):
    def test_constants(self):
        for n in (0, 7, 42, 2147483647):
            with self.subTest(n=n):
                self.assertIn(f"movl ${n}, %eax", compile_c(
                    f"int main(void) {{ return {n}; }}"))

    def test_invalid(self):
        for body in ("return 7", "return 08;", "return 2147483648;", "return x;"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                compile_c("int main(void) {" + body + "}")
