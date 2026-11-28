"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing


class Parser:
    """
    # Parser
    
    Handles the parsing of a single .vm file, and encapsulates access to the
    input code. It reads VM commands, parses them, and provides convenient 
    access to their components. 
    In addition, it removes all white space and comments.

    ## VM Language Specification

    A .vm file is a stream of characters. If the file represents a
    valid program, it can be translated into a stream of valid assembly 
    commands. VM commands may be separated by an arbitrary number of whitespace
    characters and comments, which are ignored. Comments begin with "//" and
    last until the line's end.
    The different parts of each VM command may also be separated by an arbitrary
    number of non-newline whitespace characters.

    - Arithmetic commands:
      - add, sub, and, or, eq, gt, lt
      - neg, not, shiftleft, shiftright
    - Memory segment manipulation:
      - push <segment> <number>
      - pop <segment that is not constant> <number>
      - <segment> can be any of: argument, local, static, constant, this, that, 
                                 pointer, temp
    - Branching (only relevant for project 8):
      - label <label-name>
      - if-goto <label-name>
      - goto <label-name>
      - <label-name> can be any combination of non-whitespace characters.
    - Functions (only relevant for project 8):
      - call <function-name> <n-args>
      - function <function-name> <n-vars>
      - return
    """

    def __init__(self, input_file: typing.TextIO) -> None:
        """Gets ready to parse the input file.

        Args:
            input_file (typing.TextIO): input file.
        """
        # Your code goes here!
        # A good place to start is to read all the lines of the input:
        input_lines = input_file.read().splitlines()
        input=[line.split("//",1)[0].strip().split() for line in input_lines]
        input=[inp for inp in input if inp]
        self.index=-1
        self.input_array=input
        return

    def has_more_commands(self) -> bool:
        """Are there more commands in the input?

        Returns:
            bool: True if there are more commands, False otherwise.
        """
        return self.index + 1 < len(self.input_array)

    def advance(self) -> None:
        """Reads the next command from the input and makes it the current 
        command. Should be called only if has_more_commands() is true. Initially
        there is no current command.
        """
        # Your code goes here!
        self.index +=1
        return

    def command_type(self) -> str:
        """
        Returns:
            str: the type of the current VM command.
            "C_ARITHMETIC" is returned for all arithmetic commands.
            For other commands, can return:
            "C_PUSH", "C_POP", "C_LABEL", "C_GOTO", "C_IF", "C_FUNCTION",
            "C_RETURN", "C_CALL".
        """
        # Your code goes here!
        if self.input_array[self.index][0] in ["add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not", "shiftleft", "shiftright"]:
            return "C_ARITHMETIC"
        elif self.input_array[self.index][0]=="push":
            return "C_PUSH"
        elif self.input_array[self.index][0]=="pop":
            return "C_POP"
        elif self.input_array[self.index][0]=="label":
            return "C_LABEL"
        elif self.input_array[self.index][0]=="goto":
            return "C_GOTO"
        elif self.input_array[self.index][0]=="if-goto":
            return "C_IF"
        elif self.input_array[self.index][0]=="function":
            return "C_FUNCTION"
        elif self.input_array[self.index][0]=="return":
            return "C_RETURN"
        elif self.input_array[self.index][0]=="call":
            return "C_CALL"
        else:
            raise ValueError("Invalid command type")
        pass

    def arg1(self) -> str:
        cmd_type = self.command_type()
        if cmd_type == "C_ARITHMETIC":
            return self.input_array[self.index][0]
        elif cmd_type in ["C_PUSH", "C_POP", "C_LABEL", "C_GOTO", "C_IF", "C_FUNCTION", "C_CALL"]:
            return self.input_array[self.index][1]
        else:
            raise ValueError("Invalid command type for arg1")

    def arg2(self) -> int:
        cmd_type = self.command_type()
        if cmd_type in ["C_PUSH", "C_POP", "C_FUNCTION", "C_CALL"]:
            return int(self.input_array[self.index][2])
        else:
            raise ValueError("Invalid command type for arg2")
