PY=python3

# requirement 1: the seminar grammar with some sequences
# requirement 2: the Brainrot grammar with the PIFs made by the scanner from lab 5
test:
	@for t in seminar_seq seminar_seq2 seminar_bad; do \
	  $(PY) main.py grammars/seminar.txt tests/$$t.txt out/$$t || true; done
	@for p in tests/pif/*_PIF.txt; do \
	  n=$$(basename $$p _PIF.txt); \
	  $(PY) main.py grammars/brainrot.txt $$p out/$$n || true; done
