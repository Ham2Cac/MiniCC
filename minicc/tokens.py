"""MiniCC 的词法单元类型和关键字表。"""

from dataclasses import dataclass
from enum import Enum, auto


class TokenKind(Enum):
    # 关键字
    INT = auto()
    VOID = auto()
    RETURN = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()

    # 标识符和整数常量
    IDENT = auto()
    INTEGER = auto()

    # 运算符
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    ASSIGN = auto()
    EQ = auto()
    NE = auto()
    LT = auto()
    GT = auto()
    LE = auto()
    GE = auto()

    # 分隔符
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    SEMICOLON = auto()
    COMMA = auto()

    EOF = auto()


@dataclass(frozen=True)
class Token:
    """一个词法单元。起始行号和列号均从 1 开始。"""

    kind: TokenKind
    text: str
    line: int
    column: int


KEYWORDS = {
    "int": TokenKind.INT,
    "void": TokenKind.VOID,
    "return": TokenKind.RETURN,
    "if": TokenKind.IF,
    "else": TokenKind.ELSE,
    "while": TokenKind.WHILE,
}
