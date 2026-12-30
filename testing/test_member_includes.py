#!/usr/bin/env python3
"""Check implicit and explicit includes in HTML member documentation (#12531)."""

import argparse
from pathlib import Path
import subprocess
import tempfile


SOURCE = r"""
/** A documented class. */
class Widget
{
  public:
    /** A member without an explicit include. */
    void first();

    /** A member with an explicit include.
     *  \headerfile widget.h <public.h>
     */
    void second();
};
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doxygen", default="doxygen")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "widget.h").write_text(SOURCE, encoding="utf-8")
        for verbatim in ("YES", "NO"):
            config = root / "Doxyfile"
            config.write_text(
                f'INPUT = "{root.as_posix()}/widget.h"\n'
                f'OUTPUT_DIRECTORY = "{root.as_posix()}/{verbatim}"\n'
                f"VERBATIM_HEADERS = {verbatim}\n"
                "CASE_SENSE_NAMES = YES\nGENERATE_LATEX = NO\nQUIET = YES\n",
                encoding="utf-8",
            )
            subprocess.run([args.doxygen, str(config)], check=True)
            page = (root / verbatim / "html/classWidget.html").read_text(encoding="utf-8")
            # One implicit include for Widget and one explicit include for second().
            if "A member without an explicit include." not in page:
                raise AssertionError("Missing member documentation")
            if page.count("#include") != 2 or "public.h" not in page:
                raise AssertionError(f"Unexpected includes with VERBATIM_HEADERS = {verbatim}")


if __name__ == "__main__":
    main()
