"""Entry point.

    python main.py          start the menu application
    python main.py test     run the 23 unit tests
"""
import sys
import unittest

from tracker.cli import main

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        suite = unittest.defaultTestLoader.discover("tests")
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)
    main()
