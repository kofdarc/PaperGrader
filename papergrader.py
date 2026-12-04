"""Old name of paperranker.py (the project was called PaperGrader until 4 December 2026).

Kept so that `from papergrader import ...` and `python papergrader.py ...` still work.
"""
from paperranker import *  # noqa: F401,F403
from paperranker import main

if __name__ == '__main__':
    main()
