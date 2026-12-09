# Brainrot DSL - Lab 7: LL(1) parser

Parser written in Python with the LL(1) algorithm. It reads a grammar from a
file, computes FIRST and FOLLOW, builds the LL(1) table and parses a sequence
(requirement 1) or a PIF made by the Lab 5 scanner (requirement 2).

    python3 main.py grammars/seminar.txt  tests/seminar_seq.txt      out/seminar_seq
    python3 main.py grammars/brainrot.txt tests/pif/program1_PIF.txt out/program1
    make test

Output for `<prefix>`:

| file | what it is |
|------|------------|
| `<prefix>_ll1.txt`           | productions, FIRST, FOLLOW, LL(1) table, conflicts |
| `<prefix>_productions.txt`   | 2.a string of productions (leftmost derivation) |
| `<prefix>_derivations.txt`   | 2.b string of derivations, `=>(k)` = production k applied |
| `<prefix>_tree.txt`          | 2.c parse tree as a table: index, info, father, right sibling |
| `<prefix>_syntax_errors.txt` | the syntax error (where + what was expected) or "No syntax errors." |

Files: `grammar.py` (reading the grammar, FIRST, FOLLOW), `ll1_parser.py`
(table, parsing, derivations, tree), `main.py` (input/output),
`grammars/` (seminar grammar + Brainrot grammar, numbered like rules 1..72 in
`lab6/brainrot.y`), `tests/` (sequences for the seminar grammar, `tests/pif/`
the PIFs of the Lab 6 test programs, including the `syntax_*` ones that have
one syntax error each).

The Brainrot grammar has no LL(1) conflicts, and for program1, program2 and
v11_features the parser uses exactly the same productions as the bison parser
of Lab 6.
