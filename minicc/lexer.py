from .tokens import Token, TokenKind, KEYWORDS


class Lexer:

    def __init__(self, source: str) -> None:
        # 保存传入的源代码
        self.source = source
        # 初始化字符定位下标
        self.pos = 0
        # 初始化行号
        self.line = 1
        # 初始化列号
        self.column = 1

    def peek(self, offset: int = 0) -> str:
        """查看指定偏移量处的字符，越界时返回空字符串，不移动游标。"""
        # 计算需要访问的实际下标（pos + offset）
        index = self.pos + offset
        # 判断下标是否超过合法范围
        if index >= len(self.source) or index < 0:
            # 越界返回空字符串
            return ""

        # 合法返回对应字符
        return self.source[index]

    def advance(self) -> str:
        # 调用peek()获取当前字符，并使用局部变量保存
        ch = self.peek()
        # 如果已经到达文件末尾，提前返回空字符串
        if ch == "":
            return ch
        # 将pos向前移动一位
        self.pos += 1
        # 判断当前消费字符是否为换行符
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        # 返回刚刚消费的字符
        return ch

    def skip_whitespace(self) -> None:
        while self.peek() in {" ", "\t", "\n", "\r", "\v", "\f"}:
            self.advance()

    def read_identifier(self) -> Token:
        """识别标识符和关键字。"""
        start = self.pos
        line = self.line
        column = self.column

        while (self.peek().isalnum() or self.peek() == "_") and self.peek().isascii():
            self.advance()

        text = self.source[start:self.pos]

        return Token(KEYWORDS.get(text, TokenKind.IDENT), text, line, column)

    def read_number(self) -> Token:
        """识别整数常量"""
        start = self.pos
        line = self.line
        column = self.column

        while self.peek().isdigit() and self.peek().isascii():
            self.advance()

        text = self.source[start:self.pos]

        return Token(TokenKind.INTEGER, text, line, column)
