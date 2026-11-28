"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing
import os



class CodeWriter:
    """Translates VM commands into Hack assembly code."""

    def __init__(self, output_stream: typing.TextIO) -> None:
        """Initializes the CodeWriter.

        Args:
            output_stream (typing.TextIO): output stream.
        """
        # Your code goes here!
        # Note that you can write to output_stream like so:
        # output_stream.write("Hello world! \n")
        self.output_stream = output_stream
        self.current_function = ""
        self.filename = ""
        self.comparison_counter = 0
        self.call_counter = 0
        

    def set_file_name(self, filename: str) -> None:
        """Informs the code writer that the translation of a new VM file is 
        started.

        Args:
            filename (str): The name of the VM file.
        """
        # Your code goes here!
        # This function is useful when translating code that handles the
        # static segment. For example, in order to prevent collisions between two
        # .vm files which push/pop to the static segment, one can use the current
        # file's name in the assembly variable's name and thus differentiate between
        # static variables belonging to different files.
        # To avoid problems with Linux/Windows/MacOS differences with regards
        # to filenames and paths, you are advised to parse the filename in
        # the function "translate_file" in Main.py using python's os library,
        # For example, using code similar to:
        self.filename, _ = os.path.splitext(os.path.basename(filename))
        return

    def write_arithmetic(self, command: str) -> None:
        """Writes assembly code that is the translation of the given 
        arithmetic command. For the commands eq, lt, gt, you should correctly
        compare between all numbers our computer supports, and we define the
        value "true" to be -1, and "false" to be 0.

        Args:
            command (str): an arithmetic command.
        """
        n = f"{self.filename}_{self.comparison_counter}"

        dictionary = {
        "add": "@SP\nAM=M-1\nD=M\nA=A-1\nM=D+M\n",
        "sub": "@SP\nAM=M-1\nD=M\nA=A-1\nM=M-D\n",
        "neg": "@SP\nA=M-1\nM=-M\n",

        "eq": (
            "@SP\nAM=M-1\nD=M\nA=A-1\nD=M-D\n"  # D = x - y
            f"@EQ_TRUE_{n}\nD;JEQ\n"
            "@SP\nA=M-1\nM=0\n"
            f"@EQ_END_{n}\n0;JMP\n"
            f"(EQ_TRUE_{n})\n"
            "@SP\nA=M-1\nM=-1\n"
            f"(EQ_END_{n})\n"
        ),

        "gt": (
            "@SP\nAM=M-1\nD=M\n@R13\nM=D\n"       # Save y in R13
            "@SP\nA=M-1\nD=M\n"                    # D = x
            f"@GT_X_NEG_{n}\nD;JLT\n"

            # x >= 0. If y < 0, then x > y is true.
            "@R13\nD=M\n"
            f"@GT_TRUE_{n}\nD;JLT\n"
            f"@GT_SAME_SIGN_{n}\n0;JMP\n"

            # x < 0. If y >= 0, then x > y is false.
            f"(GT_X_NEG_{n})\n"
            "@R13\nD=M\n"
            f"@GT_FALSE_{n}\nD;JGE\n"

            # Same sign: subtract and test x - y > 0.
            f"(GT_SAME_SIGN_{n})\n"
            "@SP\nA=M-1\nD=M\n@R13\nD=D-M\n"
            f"@GT_TRUE_{n}\nD;JGT\n"

            f"(GT_FALSE_{n})\n"
            "@SP\nA=M-1\nM=0\n"
            f"@GT_END_{n}\n0;JMP\n"
            f"(GT_TRUE_{n})\n"
            "@SP\nA=M-1\nM=-1\n"
            f"(GT_END_{n})\n"
        ),

        "lt": (
            "@SP\nAM=M-1\nD=M\n@R13\nM=D\n"       # Save y in R13
            "@SP\nA=M-1\nD=M\n"                    # D = x
            f"@LT_X_NEG_{n}\nD;JLT\n"

            # x >= 0. If y < 0, then x < y is false.
            "@R13\nD=M\n"
            f"@LT_FALSE_{n}\nD;JLT\n"
            f"@LT_SAME_SIGN_{n}\n0;JMP\n"

            # x < 0. If y >= 0, then x < y is true.
            f"(LT_X_NEG_{n})\n"
            "@R13\nD=M\n"
            f"@LT_TRUE_{n}\nD;JGE\n"

            # Same sign: subtract and test x - y < 0.
            f"(LT_SAME_SIGN_{n})\n"
            "@SP\nA=M-1\nD=M\n@R13\nD=D-M\n"
            f"@LT_TRUE_{n}\nD;JLT\n"

            f"(LT_FALSE_{n})\n"
            "@SP\nA=M-1\nM=0\n"
            f"@LT_END_{n}\n0;JMP\n"
            f"(LT_TRUE_{n})\n"
            "@SP\nA=M-1\nM=-1\n"
            f"(LT_END_{n})\n"
        ),

        "and": "@SP\nAM=M-1\nD=M\nA=A-1\nM=D&M\n",
        "or":  "@SP\nAM=M-1\nD=M\nA=A-1\nM=D|M\n",
        "not": "@SP\nA=M-1\nM=!M\n",
        "shiftleft":  "@SP\nA=M-1\nM=M<<\n",
        "shiftright": "@SP\nA=M-1\nM=M>>\n",
    }

        if command in dictionary:
            self.output_stream.write(dictionary[command])
            self.comparison_counter += 1
        else:
            raise ValueError(f"Invalid arithmetic command: {command}")
        return    

    def write_push_pop(self, command: str, segment: str, index: int) -> None:
        """Writes assembly code that is the translation of the given 
        command, where command is either C_PUSH or C_POP.

        Args:
            command (str): "C_PUSH" or "C_POP".
            segment (str): the memory segment to operate on.
            index (int): the index in the memory segment.
        """
        # Your code goes here!
        # Note: each reference to "static i" appearing in the file Xxx.vm should
        # be translated to the assembly symbol "Xxx.i". In the subsequent
        # assembly process, the Hack assembler will allocate these symbolic
        # variables to the RAM, starting at address 16.
        ACCESS_MAP = {
            "local": "LCL",
            "argument": "ARG",
            "this": "THIS",
            "that": "THAT",
        }
        
        if command == "C_PUSH":
            if segment in ACCESS_MAP:
                symbol = ACCESS_MAP[segment]
                self.output_stream.write(
                    f"@{index}\n"
                    f"D=A\n"
                    f"@{symbol}\n"
                    f"A=M+D\n"
                    f"D=M\n"
                    f"@SP\n"
                    f"A=M\n"
                    f"M=D\n"
                    f"@SP\n"
                    f"M=M+1\n"
                )
            elif segment == "constant":
                self.output_stream.write(
                            f"@{index}\n"
                            f"D=A\n"
                            f"@SP\n"
                            f"A=M\n"
                            f"M=D\n"
                            f"@SP\n"
                            f"M=M+1\n"
                        ) 
            elif segment == "temp":
                self.output_stream.write(
                    f"@{5 + index}\n"
                    f"D=M\n"
                    f"@SP\n"
                    f"A=M\n"
                    f"M=D\n"
                    f"@SP\n"
                    f"M=M+1\n"
                )
            elif segment == "pointer":
                symbol = "THIS" if index == 0 else "THAT"
                self.output_stream.write(
                    f"@{symbol}\n"
                    f"D=M\n"
                    f"@SP\n"
                    f"A=M\n"
                    f"M=D\n"
                    f"@SP\n"
                    f"M=M+1\n"
                )
            elif segment == "static":
                self.output_stream.write(
                    f"@{self.filename}.{index}\n"
                    f"D=M\n"
                    f"@SP\n"
                    f"A=M\n"
                    f"M=D\n"
                    f"@SP\n"
                    f"M=M+1\n"
                )

        elif command == "C_POP":
            if segment in ACCESS_MAP:
                symbol = ACCESS_MAP[segment]
                self.output_stream.write(
                        f"@{index}\n"
                        f"D=A\n"
                        f"@{symbol}\n"
                        f"D=M+D\n"
                        f"@R13\n"
                        f"M=D\n"
                        f"@SP\n"
                        f"M=M-1\n"
                        f"A=M\n"
                        f"D=M\n"
                        f"@R13\n"
                        f"A=M\n"
                        f"M=D\n"
                    )
            elif segment == "temp":
                self.output_stream.write(
                    f"@SP\n"
                    f"AM=M-1\n"
                    f"D=M\n"
                    f"@{5 + index}\n"
                    f"M=D\n"
                )
            elif segment == "pointer":
                symbol = "THIS" if index == 0 else "THAT"
                self.output_stream.write(
                    f"@SP\n"
                    f"AM=M-1\n"
                    f"D=M\n"
                    f"@{symbol}\n"
                    f"M=D\n"
                )
            elif segment == "static":
                self.output_stream.write(
                    f"@SP\n"
                    f"AM=M-1\n"
                    f"D=M\n"
                    f"@{self.filename}.{index}\n"
                    f"M=D\n"
                )
            

    def write_label(self, label: str) -> None:
        """Writes assembly code that affects the label command. 
        Let "Xxx.foo" be a function within the file Xxx.vm. The handling of
        each "label bar" command within "Xxx.foo" generates and injects the symbol
        "Xxx.foo$bar" into the assembly code stream.
        When translating "goto bar" and "if-goto bar" commands within "foo",
        the label "Xxx.foo$bar" must be used instead of "bar".

        Args:
            label (str): the label to write.
        """
        
        final_label = f"{self.current_function}${label}" if self.current_function else label
        self.output_stream.write(f"({final_label})\n")
    
    def write_goto(self, label: str) -> None:
        """Writes assembly code that affects the goto command.

        Args:
            label (str): the label to go to.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        final_label = f"{self.current_function}${label}" if self.current_function else label
        self.output_stream.write(
            f"@{final_label}\n"
            "0;JMP\n")
    
    def write_if(self, label: str) -> None:
        """Writes assembly code that affects the if-goto command. 

        Args:
            label (str): the label to go to.
        """
        final_label = f"{self.current_function}${label}" if self.current_function else label
        self.output_stream.write(
            "@SP\n"
            "M=M-1\n"
            "A=M\n"
            "D=M\n"
            f"@{final_label}\n"
            "D;JNE\n"
        )

    def write_init(self) -> None:
        self.output_stream.write(
            "@256\n"
            "D=A\n"
            "@SP\n"
            "M=D\n"
        )
        self.write_call("Sys.init", 0)
    
    def write_function(self, function_name: str, n_vars: int) -> None:
        """Writes assembly code that affects the function command. 
        The handling of each "function Xxx.foo" command within the file Xxx.vm
        generates and injects a symbol "Xxx.foo" into the assembly code stream,
        that labels the entry-point to the function's code.
        In the subsequent assembly process, the assembler translates this 
        symbol into the physical address where the function code starts.

        Args:
            function_name (str): the name of the function.
            n_vars (int): the number of local variables of the function.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        # The pseudo-code of "function function_name n_vars" is:
        # (function_name)       // injects a function entry label into the code
        # repeat n_vars times:  // n_vars = number of local variables
        #   push constant 0     // initializes the local variables to 0
        self.current_function = function_name
        self.output_stream.write(f"({function_name})\n")
        for _ in range(n_vars):
            self.write_push_pop("C_PUSH", "constant", 0)
    
    def write_call(self, function_name: str, n_args: int) -> None:
        return_label = f"{self.current_function}$ret.{self.call_counter}"
        self.call_counter += 1

        # Push the return address.
        self.output_stream.write(
            f"@{return_label}\n"
            "D=A\n"
            "@SP\n"
            "A=M\n"
            "M=D\n"
            "@SP\n"
            "M=M+1\n"
        )

        # Save the caller's four pointers.
        for segment in ("LCL", "ARG", "THIS", "THAT"):
            self.output_stream.write(
                f"@{segment}\n"
                "D=M\n"
                "@SP\n"
                "A=M\n"
                "M=D\n"
                "@SP\n"
                "M=M+1\n"
            )

        self.output_stream.write(
            "@SP\n"
            "D=M\n"
            "@5\n"
            "D=D-A\n"
            f"@{n_args}\n"
            "D=D-A\n"
            "@ARG\n"
            "M=D\n"

            "@SP\n"
            "D=M\n"
            "@LCL\n"
            "M=D\n"

            f"@{function_name}\n"
            "0;JMP\n"
            f"({return_label})\n"
        )
        return 

    def write_return(self) -> None:
            """Writes assembly code that affects the return command."""
            # This is irrelevant for project 7,
            # you will implement this in project 8!
            # The pseudo-code of "return" is:
            # frame = LCL                   // frame is a temporary variable
            # return_address = *(frame-5)   // puts the return address in a temp var
            # *ARG = pop()                  // repositions the return value for the caller
            # SP = ARG + 1                  // repositions SP for the caller
            # THAT = *(frame-1)             // restores THAT for the caller
            # THIS = *(frame-2)             // restores THIS for the caller
            # ARG = *(frame-3)              // restores ARG for the caller
            # LCL = *(frame-4)              // restores LCL for the caller
            # goto return_address           // go to the return address
            self.output_stream.write(
            # frame = LCL
            "@LCL\n"
            "D=M\n"
            "@R13\n"
            "M=D\n"

            # return_address = *(frame - 5)
            "@5\n"
            "D=A\n"
            "@R13\n"
            "A=M-D\n"
            "D=M\n"
            "@R14\n"
            "M=D\n"

            # *ARG = top stack value
            "@SP\n"
            "A=M-1\n"
            "D=M\n"
            "@ARG\n"
            "A=M\n"
            "M=D\n"

            # SP = ARG + 1
            "@ARG\n"
            "D=M+1\n"
            "@SP\n"
            "M=D\n"
        )

            for segment in ["THAT", "THIS", "ARG", "LCL"]:
                self.output_stream.write(
                    "@R13\n"
                    "AM=M-1\n"
                    "D=M\n"
                    f"@{segment}\n"
                    "M=D\n"
                )

            # Jump to the saved return address.
            self.output_stream.write(
                "@R14\n"
                "A=M\n"
                "0;JMP\n"
            )