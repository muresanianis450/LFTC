"""
grammar.py - Lab 7 (parser), Brainrot DSL

Here I read a context free grammar from a text file and I compute FIRST and
FOLLOW for it, because the LL(1) table is built from these two.

Format of a grammar file (see grammars/seminar.txt):
    N: E E' T T' F            <- the nonterminals, separated by spaces
    T: + * ( ) a              <- the terminals, separated by spaces
    S: E                      <- the start symbol
    P:                        <- after this line come the productions
    E -> T E'
    E' -> + T E' | eps        <- "|" separates the alternatives, eps = epsilon
Lines starting with # are comments.
Every alternative is a separate production and they are numbered 1, 2, 3, ...
in the order they appear in the file (I need these numbers for the output).
"""

EPS = "eps"   # how I write epsilon in the grammar files
END = "$"     # end of input marker (used in FOLLOW and in the LL(1) table)


class Grammar:
    def __init__(self, path):
        self.nonterminals = []
        self.terminals = []
        self.start = None
        # every production is a pair (left side, list with the symbols of the right side)
        # an epsilon production has an empty list as right side
        # production number k is self.productions[k - 1]
        self.productions = []

        self.read(path)
        self.check()

        # FIRST is computed for every nonterminal, FOLLOW also
        self.first = self.compute_first()
        self.follow = self.compute_follow()

    # ------------------------------------------------------------------
    #  reading the file
    # ------------------------------------------------------------------
    def read(self, path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                # careful: the order of the ifs matters, because the T: line of
                # my DSL contains "->" (it is a terminal there, the select operator)
                if line.startswith("N:"):
                    self.nonterminals = line[2:].split()
                elif line.startswith("T:"):
                    self.terminals = line[2:].split()
                elif line.startswith("S:"):
                    self.start = line[2:].strip()
                elif line == "P:":
                    continue
                else:
                    # "A -> x y | z" : I split only on the FIRST "->", so a
                    # terminal "->" on the right side does not break anything
                    left, right = line.split("->", 1)
                    left = left.strip()
                    for alternative in right.split("|"):
                        symbols = alternative.split()
                        if symbols == [EPS]:
                            symbols = []          # epsilon = nothing on the right side
                        self.productions.append((left, symbols))

    def check(self):
        """small checks, so I find typos in the grammar file quickly"""
        if self.start not in self.nonterminals:
            raise ValueError("the start symbol %s is not a nonterminal" % self.start)
        for left, right in self.productions:
            if left not in self.nonterminals:
                raise ValueError("%s is on the left side but it is not a nonterminal" % left)
            for s in right:
                if s not in self.nonterminals and s not in self.terminals:
                    raise ValueError("unknown symbol %s in a production of %s" % (s, left))

    def is_nonterminal(self, symbol):
        return symbol in self.nonterminals

    def production_text(self, number):
        """production number -> 'A -> x y' (used when I print things)"""
        left, right = self.productions[number - 1]
        return "%s -> %s" % (left, " ".join(right) if right else EPS)

    # ------------------------------------------------------------------
    #  FIRST
    # ------------------------------------------------------------------
    def first_of(self, symbols):
        """FIRST of a sequence of symbols X1 X2 ... Xn.
        I go from left to right: I add FIRST(Xi) without epsilon and I only
        continue with Xi+1 if Xi can become epsilon. If all of them can become
        epsilon (or the sequence is empty), epsilon is in the result."""
        result = set()
        for s in symbols:
            if s in self.terminals:
                result.add(s)          # a terminal: FIRST is the terminal itself, stop here
                return result
            result |= self.first[s] - {EPS}
            if EPS not in self.first[s]:
                return result          # this nonterminal can't disappear, so stop
        result.add(EPS)                # every symbol can disappear
        return result

    def compute_first(self):
        # I start with empty sets and repeat until nothing changes anymore
        # (the classic fixed point algorithm from the course)
        self.first = {A: set() for A in self.nonterminals}
        changed = True
        while changed:
            changed = False
            for left, right in self.productions:
                new = self.first_of(right)
                if not new <= self.first[left]:
                    self.first[left] |= new
                    changed = True
        return self.first

    # ------------------------------------------------------------------
    #  FOLLOW
    # ------------------------------------------------------------------
    def compute_follow(self):
        # rules:
        #   1. $ is in FOLLOW(start)
        #   2. for A -> x B y : FIRST(y) without eps goes in FOLLOW(B)
        #   3. for A -> x B y with eps in FIRST(y) (or y empty): FOLLOW(A) goes in FOLLOW(B)
        follow = {A: set() for A in self.nonterminals}
        follow[self.start].add(END)
        changed = True
        while changed:
            changed = False
            for left, right in self.productions:
                for i, B in enumerate(right):
                    if not self.is_nonterminal(B):
                        continue
                    rest = self.first_of(right[i + 1:])   # FIRST of what comes after B
                    new = rest - {EPS}
                    if EPS in rest:
                        new |= follow[left]
                    if not new <= follow[B]:
                        follow[B] |= new
                        changed = True
        return follow
