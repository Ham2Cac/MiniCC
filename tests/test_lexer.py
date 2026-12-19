import unittest

from minicc.lexer import Lexer
from minicc.tokens import TokenKind, Token, KEYWORDS


class LexerTests(unittest.TestCase):
    def test_peek(self):
        lexer = Lexer("abc")

        self.assertEqual(lexer.peek(), "a")
        self.assertEqual(lexer.peek(1), "b")
        self.assertEqual(lexer.peek(2), "c")
        self.assertEqual(lexer.peek(3), "")
        self.assertEqual(lexer.pos, 0)

    def test_read_identifier(self):
        cases = [
            ("main", TokenKind.IDENT),
            ("int", TokenKind.INT),
            ("void", TokenKind.VOID),
            ("return", TokenKind.RETURN),
            ("if", TokenKind.IF),
            ("else", TokenKind.ELSE),
            ("while", TokenKind.WHILE),
            ("returnValue", TokenKind.IDENT),
            ("_count", TokenKind.IDENT),
            ("abc123", TokenKind.IDENT),
            ("user_name", TokenKind.IDENT),
            ("While", TokenKind.IDENT),
        ]

        for source, expected in cases:
            with self.subTest(source=source):
                lexer = Lexer(source)
                token = lexer.read_identifier()

                self.assertEqual(token.text, source)
                self.assertEqual(token.kind, expected)
                self.assertEqual(lexer.peek(), "")

        cases = [
            ("main(", "main", "("),
            ("result=42", "result", "="),
            ("count+1", "count", "+"),
            ("abc def", "abc", " "),
            ("abc中文", "abc", "中"),
            ("value;", "value", ";"),
            ("name\n", "name", "\n"),
        ]

        for source, expected_text, next_char in cases:
            with self.subTest(source=source):
                lexer = Lexer(source)
                token = lexer.read_identifier()

                self.assertEqual(token.text, expected_text)
                self.assertEqual(token.kind, TokenKind.IDENT)
                self.assertEqual(lexer.pos, len(expected_text))
                self.assertEqual(lexer.peek(), next_char)

    def test_read_number(self):
        cases = [
            "0",
            "1",
            "42",
            "123456",
            "2147483647",
            "2147483648",
            "000123",
            "08",
        ]

        for source in cases:
            with self.subTest(source=source):
                lexer = Lexer(source)
                token = lexer.read_number()

                self.assertEqual(token.kind, TokenKind.INTEGER)
                self.assertEqual(token.text, source)
                self.assertEqual(lexer.pos, len(source))
                self.assertEqual(lexer.peek(), "")

    def test_read_number_boundary(self):
        cases = [
            ("123+456", "123", "+"),
            ("42;", "42", ";"),
            ("100-50", "100", "-"),
            ("12*34", "12", "*"),
            ("100/2", "100", "/"),
            ("123abc", "123", "a"),
            ("42 100", "42", " "),
            ("123\n456", "123", "\n"),
            ("3.14", "3", "."),
            ("100)", "100", ")"),
        ]

        for source, expected_text, next_char in cases:
            with self.subTest(source=source):
                lexer = Lexer(source)
                token = lexer.read_number()

                self.assertEqual(token.kind, TokenKind.INTEGER)
                self.assertEqual(token.text, expected_text)
                self.assertEqual(lexer.pos, len(expected_text))
                self.assertEqual(lexer.peek(), next_char)

    def test_read_number_position(self):
        cases = [
            ("42", 1, 1),
            ("   42", 1, 4),
            ("\n42", 2, 1),
            ("\n    42", 2, 5),
            ("\n\n  42", 3, 3),
        ]

        for source, expected_line, expected_column in cases:
            with self.subTest(source=source):
                lexer = Lexer(source)
                lexer.skip_whitespace()

                token = lexer.read_number()

                self.assertEqual(token.kind, TokenKind.INTEGER)
                self.assertEqual(token.text, "42")
                self.assertEqual(token.line, expected_line)
                self.assertEqual(token.column, expected_column)

    def test_read_number_ascii(self):
        cases = [
            ("123４５", "123", "４"),
            ("42²", "42", "²"),
            ("100中文", "100", "中"),
        ]

        for source, expected_text, next_char in cases:
            with self.subTest(source=source):
                lexer = Lexer(source)
                token = lexer.read_number()

                self.assertEqual(token.kind, TokenKind.INTEGER)
                self.assertEqual(token.text, expected_text)
                self.assertEqual(lexer.peek(), next_char)
