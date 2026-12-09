"""
ll1_parser.py - Lab 7 (parser), Brainrot DSL

The LL(1) parser: the table M[A, a] is built from FIRST and FOLLOW and then the
input is parsed with a stack (the algorithm from the seminar).

The output of the parser is the string of productions (a leftmost derivation).
From it I also make the other 2 representations of the parse tree:
  - the string of derivations   S => ... => the input
  - the table with father and right sibling for every node of the tree
  
"""

from grammar import EPS, END


class ParseError(Exception):
    """syntax error: position = index of the token in the input (from 1),
    found = the terminal that was found, expected = what would have been ok"""
    def __init__(self, position, found, expected):
        self.position = position
        self.found = found
        self.expected = expected
        super().__init__("syntax error at token #%d: found '%s', expected one of: %s"
                         % (position, found, ", ".join(expected)))


class LL1Parser:
    def __init__(self, grammar):
        self.g = grammar
        self.table = {}        # self.table[(A, a)] = number of the production to use
        self.conflicts = []    # if this is not empty, the grammar is not LL(1)
        self.build_table()

    # ------------------------------------------------------------------
    #  the LL(1) table
    # ------------------------------------------------------------------
    def build_table(self):
        # for every production A -> alpha (number k):
        #   - for every terminal a in FIRST(alpha):           M[A, a] = k
        #   - if eps in FIRST(alpha), for every b in FOLLOW(A): M[A, b] = k
        # if a cell gets 2 different productions we have a conflict
        for k, (A, alpha) in enumerate(self.g.productions, start=1):
            first = self.g.first_of(alpha)
            columns = first - {EPS}
            if EPS in first:
                columns |= self.g.follow[A]
            for a in columns:
                old = self.table.get((A, a))
                if old is not None and old != k:
                    self.conflicts.append((A, a, old, k))
                else:
                    self.table[(A, a)] = k

    def is_ll1(self):
        return not self.conflicts

    # ------------------------------------------------------------------
    #  parsing
    # ------------------------------------------------------------------
    def parse(self, tokens):
        """tokens = list of terminals (strings).
        Returns the string of productions as a list of production numbers.
        Raises ParseError if the sequence is not accepted."""
        if not self.is_ll1():
            raise ValueError("the grammar is not LL(1), I can't parse with it")

        tokens = list(tokens) + [END]   # I put $ at the end of the input
        stack = [END, self.g.start]     # the top of the stack is the END of the python list
        i = 0                           # position in the input
        output = []                     # the production string

        while True:
            top = stack.pop()
            a = tokens[i]

            if top == END:
                # stack is empty -> accept only if the input is also finished
                if a == END:
                    return output
                raise ParseError(i + 1, a, [END])

            if not self.g.is_nonterminal(top):
                # terminal on top: it must be the same as the current token ("pop")
                if top == a:
                    i += 1
                    continue
                raise ParseError(i + 1, a, [top])

            # nonterminal on top: look in the table which production to use ("push")
            k = self.table.get((top, a))
            if k is None:
                expected = sorted(t for (A, t) in self.table if A == top)
                raise ParseError(i + 1, a, expected)
            output.append(k)
            right = self.g.productions[k - 1][1]
            # the right side goes on the stack reversed, so its first symbol is on top
            stack.extend(reversed(right))

    # ------------------------------------------------------------------
    #  representation 2.b: the string of derivations
    # ------------------------------------------------------------------
    def derivations(self, productions):
        """Starting from S, every production replaces the leftmost nonterminal
        (because LL(1) gives a leftmost derivation). Returns a list of lines."""
        form = [self.g.start]                      # the current sentential form
        lines = [" ".join(form)]
        for k in productions:
            A, right = self.g.productions[k - 1]
            # find the leftmost nonterminal, it must be A
            pos = next(j for j, s in enumerate(form) if self.g.is_nonterminal(s))
            assert form[pos] == A
            form = form[:pos] + right + form[pos + 1:]
            lines.append("=>(%d) %s" % (k, " ".join(form) if form else EPS))
        return lines

    # ------------------------------------------------------------------
    #  representation 2.c: table with father and sibling
    # ------------------------------------------------------------------
    def tree_table(self, productions, lexemes=None):
        """Builds the parse tree from the string of productions.
        Returns a list of rows (index, info, father, right_sibling); the nodes
        are numbered from 1 and 0 means "no father" / "no right sibling".
        lexemes (optional) = the real text of every token, so in the table I
        can show identifier (squad) instead of just identifier."""
        info = [None]      # info[i] = symbol of node i      (position 0 is not used)
        father = [None]
        sibling = [None]
        children = [None]  # children[i] = list with the children of node i

        def new_node(symbol, dad):
            info.append(symbol)
            father.append(dad)
            sibling.append(0)
            children.append([])
            return len(info) - 1

        prods = iter(productions)

        def expand(node):
            # the next production in the string is exactly the one used for this
            # node, because the string is in the order of a leftmost derivation
            # and I visit the tree in the same order (preorder, left to right)
            A, right = self.g.productions[next(prods) - 1]
            symbols = right if right else [EPS]   # epsilon gets a leaf too
            previous = 0
            # first I create all the children (so brothers get consecutive numbers)
            for s in symbols:
                child = new_node(s, node)
                children[node].append(child)
                if previous:
                    sibling[previous] = child
                previous = child
            # then I expand the children that are nonterminals, from left to right
            for child in children[node]:
                if self.g.is_nonterminal(info[child]):
                    expand(child)

        root = new_node(self.g.start, 0)
        expand(root)

        # put the real token text on the leaves: the leaves read from left to
        # right (without the eps ones) are exactly the tokens of the input
        if lexemes is not None:
            leaves = []

            def collect(node):
                if not children[node]:
                    if info[node] != EPS:
                        leaves.append(node)
                for c in children[node]:
                    collect(c)
            collect(root)
            for node, text in zip(leaves, lexemes):
                if text != info[node]:
                    info[node] = "%s (%s)" % (info[node], text)

        return [(i, info[i], father[i], sibling[i]) for i in range(1, len(info))]
