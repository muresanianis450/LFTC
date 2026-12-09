"""
main.py - Lab 7 (parser), Brainrot DSL

Usage:
    python main.py <grammar file> <input file> <output prefix>

The input file can be:
  - a sequence of terminals separated by spaces/newlines (requirement 1), ex:
        a * ( a + a )
  - a PIF made by my scanner from Lab 5 (requirement 2); I recognise it
    because its first line is the header "CODE TOKEN ST_POS"

Output files (prefix = the 3rd argument):
    <prefix>_ll1.txt            FIRST, FOLLOW and the LL(1) table of the grammar
    <prefix>_productions.txt    2.a the string of productions
    <prefix>_derivations.txt    2.b the string of derivations
    <prefix>_tree.txt           2.c the table with father and sibling
    <prefix>_syntax_errors.txt  the syntax error, or "No syntax errors."
"""
import sys

from grammar import Grammar, END
from ll1_parser import LL1Parser, ParseError

# the codes of my PIF (the same list as in lab5/brainrot_scanner.py and tokens.h):
# 0 = identifier, 1 = constant, 2..14 = keywords, then the operators/separators
PIF_CODES = ["identifier", "constant",
             "Peigengoo", "Gojo_Satoru", "SIXSEVEN", "Tralalero_Tralala",
             "Cappuccino_Assassino", "Hipocactus", "Bombombini_Gusini", "Trippi_Troppi",
             "Bombardiro_Crocodilo", "Tung_Tung_Tung_Sahur", "Cheese_Rattatino",
             "Shpioniro_Golubiro", "Chimpanzini_Bananini",
             "==", "!=", ">", "<", ">=", "<=", "=", "+", "-", "->",
             "(", ")", "[", "]", "{", "}", ",", ":", "."]


def read_input(path):
    """Returns 3 lists of the same length:
         terminals - what the parser sees (identifier, number, Peigengoo, ...)
         lexemes   - the real text of the token (squad, 30, Peigengoo, ...)
         where     - where the token is in the file, for the error messages"""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    terminals, lexemes, where = [], [], []

    if lines and lines[0].startswith("CODE"):
        # ---- a PIF: every line is   CODE  TOKEN  ST_POS ----
        for line_no, line in enumerate(lines[1:], start=2):
            if not line.strip():
                continue
            code_text, rest = line.split(None, 1)
            # the token text is between the code and the ST_POS (last column);
            # a string constant can contain spaces so I cut from the right
            text = rest.rsplit(None, 1)[0].strip()
            code = int(code_text)
            if code == 0:
                terminal = "identifier"
            elif code == 1:
                # in my PIF numbers and strings both have code 1 (constant),
                # but the grammar needs to know which one it is: strings start with "
                terminal = "string" if text.startswith('"') else "number"
            else:
                terminal = PIF_CODES[code]
            terminals.append(terminal)
            lexemes.append(text)
            where.append("PIF line %d" % line_no)
    else:
        # ---- a simple sequence of terminals (for the seminar grammar) ----
        for line_no, line in enumerate(lines, start=1):
            for word in line.split():
                terminals.append(word)
                lexemes.append(word)
                where.append("line %d" % line_no)

    return terminals, lexemes, where


def write_ll1_info(path, g, parser):
    """FIRST, FOLLOW and the table, useful for checking and for the documentation"""
    with open(path, "w", encoding="utf-8") as f:
        f.write("PRODUCTIONS\n")
        for k in range(1, len(g.productions) + 1):
            f.write("%3d. %s\n" % (k, g.production_text(k)))
        f.write("\nFIRST\n")
        for A in g.nonterminals:
            f.write("  FIRST(%s) = { %s }\n" % (A, ", ".join(sorted(g.first[A]))))
        f.write("\nFOLLOW\n")
        for A in g.nonterminals:
            f.write("  FOLLOW(%s) = { %s }\n" % (A, ", ".join(sorted(g.follow[A]))))
        f.write("\nLL(1) TABLE (only the cells that are not empty)\n")
        for A in g.nonterminals:
            for a in g.terminals + [END]:
                if (A, a) in parser.table:
                    k = parser.table[(A, a)]
                    f.write("  M[%s, %s] = %d   (%s)\n" % (A, a, k, g.production_text(k)))
        f.write("\nCONFLICTS: %s\n" % ("none, the grammar is LL(1)" if parser.is_ll1() else ""))
        for A, a, old, new in parser.conflicts:
            f.write("  M[%s, %s]: production %d and production %d\n" % (A, a, old, new))


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    grammar_file, input_file, prefix = sys.argv[1:]

    g = Grammar(grammar_file)
    parser = LL1Parser(g)
    write_ll1_info(prefix + "_ll1.txt", g, parser)
    if not parser.is_ll1():
        print("%s is not LL(1), see %s_ll1.txt" % (grammar_file, prefix))
        return 1

    terminals, lexemes, where = read_input(input_file)

    # ---- parsing ----
    try:
        productions = parser.parse(terminals)
    except ParseError as e:
        # tell the user where the error is: the line of the input / PIF
        if e.position <= len(where):
            place = "%s, token #%d '%s'" % (where[e.position - 1], e.position, lexemes[e.position - 1])
        else:
            place = "end of input"
        message = "Syntax error at %s: expected one of: %s" % (place, ", ".join(e.expected))
        with open(prefix + "_syntax_errors.txt", "w", encoding="utf-8") as f:
            f.write(message + "\n")
        for suffix in ("_productions.txt", "_derivations.txt", "_tree.txt"):
            with open(prefix + suffix, "w", encoding="utf-8") as f:
                f.write("No output: the input was rejected (see %s_syntax_errors.txt)\n" % prefix)
        print("%s: REJECTED - %s" % (input_file, message))
        return 1

    with open(prefix + "_syntax_errors.txt", "w", encoding="utf-8") as f:
        f.write("No syntax errors.\n")

    # ---- 2.a the string of productions ----
    with open(prefix + "_productions.txt", "w", encoding="utf-8") as f:
        f.write("STRING OF PRODUCTIONS (%d productions, leftmost derivation)\n\n" % len(productions))
        f.write(" ".join(str(k) for k in productions) + "\n\n")
        for step, k in enumerate(productions, start=1):
            f.write("%4d. %3d  %s\n" % (step, k, g.production_text(k)))

    # ---- 2.b the string of derivations ----
    with open(prefix + "_derivations.txt", "w", encoding="utf-8") as f:
        f.write("STRING OF DERIVATIONS (=>(k) means production k was applied)\n\n")
        f.write("\n".join(parser.derivations(productions)) + "\n")

    # ---- 2.c table with father and sibling ----
    rows = parser.tree_table(productions, lexemes)
    width = max(len(info) for _, info, _, _ in rows) + 2
    with open(prefix + "_tree.txt", "w", encoding="utf-8") as f:
        f.write("PARSE TREE (0 = no father / no right sibling)\n\n")
        f.write("%-6s %-*s %-7s %s\n" % ("INDEX", width, "INFO", "FATHER", "SIBLING"))
        for index, info, dad, sibling in rows:
            f.write("%-6d %-*s %-7d %d\n" % (index, width, info, dad, sibling))

    print("%s: accepted, %d tokens, %d productions, %d tree nodes -> %s_*.txt"
          % (input_file, len(terminals), len(productions), len(rows), prefix))
    return 0


if __name__ == "__main__":
    sys.exit(main())
