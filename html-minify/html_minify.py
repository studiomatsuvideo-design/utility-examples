#!/usr/bin/env python3
"""Generic CSS/JS comment stripping and one-line minify helpers.

Extracted from a WordPress LP builder. No site identifiers, no I/O, no network.
"""
from __future__ import annotations

import re


class MinifyError(Exception):
    pass


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise MinifyError(msg)


def minify_css(css: str) -> str:
    """文字列（"…" '…'）を保護しつつ、コメント除去・空白圧縮・1行化する。"""
    out: list[str] = []
    i, n = 0, len(css)
    buf: list[str] = []

    def flush() -> None:
        seg = "".join(buf)
        buf.clear()
        seg = re.sub(r"\s+", " ", seg)
        seg = re.sub(r"\s*([{};])\s*", r"\1", seg)
        out.append(seg)

    while i < n:
        c = css[i]
        if c in "\"'":
            flush()
            j = i + 1
            while j < n and css[j] != c:
                j += 2 if css[j] == "\\" else 1
            check(j < n, "CSS の文字列が閉じていません")
            s = css[i: j + 1]
            check("\n" not in s, "CSS の文字列内に改行があります")
            out.append(s)
            i = j + 1
        elif css.startswith("/*", i):
            j = css.find("*/", i + 2)
            check(j != -1, "CSS コメントが閉じていません")
            buf.append(" ")
            i = j + 2
        else:
            buf.append(c)
            i += 1
    flush()
    return "".join(out).strip()


_REGEX_PREV = set("(,=:[!&|?{};+-*%~^<>")
_REGEX_KEYWORDS = {"return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "instanceof"}


def strip_js_comments(js: str) -> str:
    """文字列・正規表現リテラルを保護して /* */ と // コメントを除去する。"""
    out: list[str] = []
    i, n = 0, len(js)

    def last_sig() -> tuple[str, str]:
        text = "".join(out).rstrip()
        if not text:
            return "", ""
        m = re.search(r"[A-Za-z_$][\w$]*$", text)
        return text[-1], (m.group(0) if m else "")

    while i < n:
        c = js[i]
        if c in "\"'`":
            check(c != "`", "テンプレートリテラルは未対応です（1行化の安全性を保証できないため）")
            j = i + 1
            while j < n and js[j] != c:
                check(js[j] != "\n", "JS の文字列内に改行があります")
                j += 2 if js[j] == "\\" else 1
            out.append(js[i: j + 1])
            i = j + 1
        elif js.startswith("/*", i):
            j = js.find("*/", i + 2)
            check(j != -1, "JS コメントが閉じていません")
            out.append(" ")
            i = j + 2
        elif js.startswith("//", i):
            j = js.find("\n", i)
            i = n if j == -1 else j
        elif c == "/":
            prev, word = last_sig()
            if prev == "" or prev in _REGEX_PREV or word in _REGEX_KEYWORDS:
                j, in_class = i + 1, False
                while j < n:
                    ch = js[j]
                    check(ch != "\n", "JS の正規表現リテラルが閉じていません")
                    if ch == "\\":
                        j += 2
                        continue
                    if ch == "[":
                        in_class = True
                    elif ch == "]":
                        in_class = False
                    elif ch == "/" and not in_class:
                        break
                    j += 1
                j += 1
                while j < n and (js[j].isalpha()):
                    j += 1
                out.append(js[i:j])
                i = j
            else:
                out.append(c)
                i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def minify_js(js: str) -> str:
    """コメント除去後、行頭末の空白を落として1行に連結する（改行に依存する ASI は事前に検出して停止）。"""
    body = strip_js_comments(js)
    lines = [ln.strip() for ln in body.split("\n")]
    lines = [ln for ln in lines if ln]
    for ln in lines:
        check(not re.search(r"\b(return|break|continue|throw)$", ln), f"改行に意味がある行があり1行化できません: {ln}")
    joined = ""
    for ln in lines:
        if joined:
            a, b = joined[-1], ln[0]
            need_space = (re.match(r"[\w$]", a) and re.match(r"[\w$]", b)) or (a in "+-" and b in "+-")
            joined += " " if need_space else ""
        joined += ln
    return joined


def collapse_html(region: str) -> str:
    """<pre>/<script>/<style> 以外: HTMLコメント除去、改行を含む空白を半角スペース1個に（表示上等価）。"""
    parts = re.split(r"(<(pre|script|style)\b[^>]*>.*?</\2>)", region, flags=re.S)
    out: list[str] = []
    i = 0
    while i < len(parts):
        seg = parts[i]
        if i % 3 == 0:
            seg = re.sub(r"<!--.*?-->", "", seg, flags=re.S)
            seg = re.sub(r"\s*\n\s*", " ", seg)
            out.append(seg)
            i += 1
        else:
            out.append(seg)
            i += 2  # 捕捉グループ（タグ名）を読み飛ばす
    return re.sub(r" {2,}(?=<)", " ", "".join(out)).strip()
