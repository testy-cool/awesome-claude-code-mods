"""Start the review server in a throwaway clone with a local bare remote, for tests/test_page.py.

  MODS_TEST_PORT=8931 python3 -B tests/fixture.py /tmp/mods-fixture-dir     (stays up until killed)
"""
import os, signal, sys, time, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_review import Env  # noqa: E402


class Fixture(Env):
    def runTest(self):
        pass


if __name__ == "__main__":
    f = Fixture()
    f.setUp()
    f.start(idle="1", retry="2")
    open(sys.argv[1], "w").write(f.tmp)
    print("fixture ready in", f.tmp, flush=True)
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    try:
        while True:
            time.sleep(1)
    finally:
        f.tearDown()
