#!/usr/bin/env python3
"""Check implicit and explicit member headers with and without source links."""

import argparse
import re
import subprocess
import tempfile
from html import unescape
from pathlib import Path

SOURCE = r"""
/** Class documentation. */
class Widget
{
public:
  /** No header specified. */
  void ordinary();

  /** Use the current header.
   *  \headerfile <>
   */
  void current();

  /** Override the header name.
   *  \headerfile widget.h "public/widget.h"
   */
  void custom();
};
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doxygen", required=True, help="path to the doxygen executable")
    args = parser.parse_args()

    doxygen = Path(args.doxygen).resolve()

    for verbatim in ("NO", "YES"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "widget.h").write_text(SOURCE, encoding="utf-8")
            # Use quotes for the inferred class header to distinguish it from \headerfile <>.
            config = f"""
INPUT = widget.h
CASE_SENSE_NAMES = YES
GENERATE_LATEX = NO
QUIET = YES
FORCE_LOCAL_INCLUDES = YES
VERBATIM_HEADERS = {verbatim}
"""
            subprocess.run([doxygen, "-"], cwd=root, check=True, input=config, text=True)
            page = (root / "html" / "classWidget.html").read_text(encoding="utf-8")
            text = unescape(re.sub(r"<[^>]+>", "", page))
            for header in ('"widget.h"', '<widget.h>', '"public/widget.h"'):
                count = text.count(f"#include {header}")
                if count != 1:
                    raise AssertionError(
                        f"Expected one #include {header} with VERBATIM_HEADERS = {verbatim}, found {count}"
                    )


if __name__ == "__main__":
    main()
