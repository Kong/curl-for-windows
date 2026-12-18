#!/usr/bin/env python3
"""Regenerate the `sources` arrays in curl.gyp from the curl submodule's
Makefile.inc source lists.

Run after updating the `curl` submodule:

    python3 gen-curl-gyp.py

libcurl target  <- curl/lib/Makefile.inc (LIB_*_CFILES groups)
curl CLI target <- curl/src/Makefile.inc (CURL_CFILES + CURLX_CFILES)
"""
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))


def read_tokens(text, name):
    """Return the space-separated tokens of a Makefile variable assignment."""
    m = re.search(r"^%s\s*=\s*(.*?)(?<!\\)$" % re.escape(name), text, re.M | re.S)
    if not m:
        raise SystemExit(f"variable {name} not found")
    body = m.group(1)
    # stop at first line that is not a continuation
    out = []
    for line in re.split(r"\\\n", body):
        out.extend(line.split())
    return out


def read_var(text, name):
    """Like read_tokens, but recursively expands $(VAR) references and keeps .c files."""
    result = []
    for tok in read_tokens(text, name):
        ref = re.fullmatch(r"\$\(([A-Za-z0-9_]+)\)", tok)
        if ref:
            result.extend(read_var(text, ref.group(1)))
        elif tok.endswith(".c"):
            result.append(tok)
    return result


def bracket_match(text, start):
    """Given index of '[', return index of matching ']'."""
    depth = 0
    for i in range(start, len(text)):
        c = text[i]
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return i
    raise SystemExit("unbalanced brackets")


def replace_sources(gyp_text, target_name, files):
    t = gyp_text.index(f"'target_name': '{target_name}'")
    s_key = gyp_text.index("'sources'", t)
    open_idx = gyp_text.index("[", s_key)
    close_idx = bracket_match(gyp_text, open_idx)
    indent = "        "
    body = ",\n".join(f"{indent}'{f}'" for f in files)
    new_block = "[\n" + body + ",\n      ]"
    return gyp_text[:open_idx] + new_block + gyp_text[close_idx + 1 :]


def main():
    lib_inc = open(os.path.join(ROOT, "curl/lib/Makefile.inc"), encoding="utf-8").read()
    src_inc = open(os.path.join(ROOT, "curl/src/Makefile.inc"), encoding="utf-8").read()
    gyp = open(os.path.join(ROOT, "curl.gyp"), encoding="utf-8").read()

    lib_groups = [
        "LIB_CFILES",
        "LIB_VAUTH_CFILES",
        "LIB_VDNS_CFILES",
        "LIB_VTLS_CFILES",
        "LIB_VQUIC_CFILES",
        "LIB_VSSH_CFILES",
        "LIB_CURLX_CFILES",
    ]
    lib_files = ["build/tool_hugehelp.c"]
    for g in lib_groups:
        for f in read_var(lib_inc, g):
            lib_files.append("curl/lib/" + f)

    src_files = []
    for g in ("CURLX_CFILES", "CURL_CFILES"):
        for f in read_var(src_inc, g):
            path = os.path.normpath(os.path.join("curl/src", f))
            src_files.append(path.replace(os.sep, "/"))

    gyp = replace_sources(gyp, "libcurl", lib_files)
    gyp = replace_sources(gyp, "curl", src_files)
    open(os.path.join(ROOT, "curl.gyp"), "w", encoding="utf-8").write(gyp)
    print(f"libcurl: {len(lib_files)} sources, curl: {len(src_files)} sources")


if __name__ == "__main__":
    main()
