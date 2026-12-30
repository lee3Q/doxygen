#!/usr/bin/env python3
"""Check implicit and explicit header files in HTML member documentation."""

import argparse
import html
from pathlib import Path
import re
import subprocess
import tempfile


SOURCE = r"""
/** A documented class. */
class Sample
{
public:
  /** No explicit header. */
  void ordinary();
  /** Use an explicit include name.
   *  \headerfile test.h "public/test.h"
   */
  void custom();
  /** Request the current file.
   *  \headerfile <>
   */
  void current();
};
"""


def check(doxygen, verbatim, browser):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "test.h").write_text(SOURCE, encoding="utf-8")
        config = f"""INPUT = test.h
VERBATIM_HEADERS = {verbatim}
SOURCE_BROWSER = {browser}
GENERATE_LATEX = NO
HAVE_DOT = NO
QUIET = YES
"""
        subprocess.run([doxygen, "-"], input=config, text=True, cwd=root, check=True)
        page = (root / "html" / "classSample.html").read_text(encoding="utf-8")
        text = html.unescape(re.sub(r"<[^>]+>", "", page))
        parts = re.split(r"Sample::(\w+)", text)
        sections = dict(zip(parts[1::2], parts[2::2]))
        sections["class"] = parts[0]
        expected = {
            "class": ["<test.h>"],
            "ordinary": [],
            "custom": ['"public/test.h"'],
            "current": ["<test.h>"],
        }
        for name, includes in expected.items():
            actual = re.findall(r"#include (\S+)", sections[name])
            if actual != includes:
                raise AssertionError(
                    f"VERBATIM_HEADERS={verbatim}, SOURCE_BROWSER={browser}: "
                    f"{name} has {actual}, expected {includes}"
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doxygen", required=True, type=Path)
    exe = parser.parse_args().doxygen.resolve()
    for verbatim, browser in [("NO", "NO"), ("YES", "NO"), ("NO", "YES")]:
        check(exe, verbatim, browser)
