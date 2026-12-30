#!/usr/bin/env python3
"""Check implicit and explicit member includes with and without a source page."""

import argparse
from pathlib import Path
import subprocess
import tempfile


def check(doxygen, verbatim, directive, member_header):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = f"""/** A documented class. */
class Example {{
public:
    /** A documented method.
     *  {directive}
     */
    void method();
}};
"""
        (root / "test.h").write_text(source, encoding="utf-8")
        config = f"""INPUT = test.h
VERBATIM_HEADERS = {verbatim}
CASE_SENSE_NAMES = YES
GENERATE_LATEX = NO
QUIET = YES
"""
        subprocess.run([doxygen, "-"], input=config, text=True, cwd=root, check=True)
        page = (root / "html/classExample.html").read_text(encoding="utf-8")
        if "A documented method." not in page:
            raise AssertionError("Missing member documentation")
        includes = [line for line in page.splitlines() if "#include" in line]
        expected = ["test.h"]
        if member_header:
            expected.append(member_header)
        if len(includes) != len(expected) or any(
            name not in line for name, line in zip(expected, includes)
        ):
            raise AssertionError(f"VERBATIM_HEADERS={verbatim}, {directive!r}: {includes}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--doxygen", required=True, type=Path)
    doxygen = parser.parse_args().doxygen.resolve()
    for verbatim in ("NO", "YES"):
        check(doxygen, verbatim, "", None)
        check(doxygen, verbatim, '@headerfile test.h "api.h"', "api.h")
        check(doxygen, verbatim, "@headerfile <>", "test.h")


if __name__ == "__main__":
    main()
