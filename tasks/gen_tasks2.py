#!/usr/bin/env python3
"""Batch-2 candidate generation: harder A-family tasks (A21-A36).

Batch 1 (A01-A20) was entirely screened out (zero-shot perfect on visible
AND held-out). Batch 2 uses deliberately fiddly tasks. B pool and pilot
tasks are reused unchanged from gen_tasks.py (their screening is cached).
Output: tasks/candidates.json (A = batch2, B = same, pilot = same).
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_tasks as g1

HERE = os.path.dirname(os.path.abspath(__file__))
A = []


def a_task(tid, func, signature, statement, ref_src, visible, heldout):
    A.append(dict(id=tid, family="A", func=func, signature=signature,
                  statement=statement, ref_src=ref_src,
                  visible_inputs=visible, heldout_inputs=heldout))


a_task("A21", "justify_text", "def justify_text(words, width):",
       "Fully justify text. Given a list of words and a line width, pack as many words per line as fit (words on a line are separated by at least one space, and a line's total length including spaces must not exceed width - except that a single word longer than width goes on its own line as-is). For every line except the last: if it has two or more words, distribute the spaces as evenly as possible between the gaps, with earlier (left) gaps receiving the extra space when the division is uneven, so the line is exactly width characters long; if it has exactly one word, pad it on the right with spaces to exactly width characters (if the word is longer than width, leave it as-is). The last line is left-justified: words separated by single spaces and NO padding at the end. Return the list of lines.",
       """def justify_text(words, width):
    lines = []
    cur = []
    cur_len = 0
    for w in words:
        add = len(w) if not cur else cur_len + 1 + len(w)
        if cur and add > width:
            lines.append(cur)
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len = add
    if cur:
        lines.append(cur)
    out = []
    for li, line in enumerate(lines):
        if li == len(lines) - 1:
            out.append(" ".join(line))
        elif len(line) == 1:
            out.append(line[0] + " " * max(0, width - len(line[0])))
        else:
            total_chars = sum(len(w) for w in line)
            spaces = width - total_chars
            gaps = len(line) - 1
            base, extra = divmod(spaces, gaps)
            s = ""
            for i, w in enumerate(line):
                s += w
                if i < gaps:
                    s += " " * (base + (1 if i < extra else 0))
            out.append(s)
    return out""",
       [[["This", "is", "an", "example", "of", "text", "justification."], 16],
        [["What", "must", "be", "acknowledgment", "shall", "be"], 16],
        [["a", "b", "c"], 3],
        [["hello"], 10]],
       [[["Science", "is", "what", "we", "understand", "well", "enough", "to", "explain", "to", "a", "computer"], 20],
        [["aa", "bb", "cc", "dd"], 5],
        [["one", "two", "three", "four", "five"], 11],
        [["supercalifragilistic", "a", "cat"], 5],
        [["x"], 1],
        [["ab", "cd", "ef", "gh", "ij"], 8],
        [["The", "quick", "brown", "fox"], 10],
        [["aaa", "bbb"], 7],
        [["mid", "sized", "words", "here", "now"], 9],
        [["end"], 3]])

a_task("A22", "bowling_score", "def bowling_score(rolls):",
       "Compute the total score of a complete game of ten-pin bowling from the list of rolls (each roll is the number of pins knocked down, 0 to 10). Standard scoring: in frames 1-9, a strike (10 on the first roll) scores 10 plus the next two rolls; a spare (10 across two rolls) scores 10 plus the next one roll; otherwise the frame scores the sum of its two rolls. The tenth frame scores simply the sum of its rolls (a strike or spare in the tenth frame earns the extra rolls, which are included in the list). The input is always a complete legal game.",
       """def bowling_score(rolls):
    score = 0
    i = 0
    for frame in range(10):
        if frame == 9:
            score += sum(rolls[i:])
        elif rolls[i] == 10:
            score += 10 + rolls[i + 1] + rolls[i + 2]
            i += 1
        elif rolls[i] + rolls[i + 1] == 10:
            score += 10 + rolls[i + 2]
            i += 2
        else:
            score += rolls[i] + rolls[i + 1]
            i += 2
    return score""",
       [[[0] * 20], [[9, 0] * 10], [[1, 4, 4, 5, 6, 4, 5, 5, 10, 0, 1, 7, 3, 6, 4, 10, 2, 8, 6]], [[5, 5] * 10 + [5]]],
       [[[10] * 12],
        [[10, 10, 10, 10, 10, 10, 10, 10, 10, 9, 1, 5]],
        [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10, 10]],
        [[3, 7, 4, 2] + [0] * 16],
        [[10, 3, 4] + [0] * 16],
        [[1] * 20],
        [[10, 10, 3, 4] + [0] * 14],
        [[0, 10, 5] + [0] * 16],
        [[7, 3, 7, 3, 7, 3, 7, 3, 7, 3, 7, 3, 7, 3, 7, 3, 7, 3, 7, 3, 7]],
        [[9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 10]]])

a_task("A23", "eval_rpn", "def eval_rpn(tokens):",
       "Evaluate an arithmetic expression given in Reverse Polish Notation. tokens is a list of strings: each is either an integer (possibly negative, e.g. '-7') or one of the operators '+', '-', '*', '/'. Apply the operators to the two most recent values in the usual RPN way. Division is integer division that truncates toward zero (so -7 / 2 = -3, not -4). Return the final integer result. The expression is always valid and never divides by zero.",
       """def eval_rpn(tokens):
    def tdiv(a, b):
        q = abs(a) // abs(b)
        return q if (a < 0) == (b < 0) else -q
    stack = []
    for t in tokens:
        if t == '+':
            b, a = stack.pop(), stack.pop(); stack.append(a + b)
        elif t == '-':
            b, a = stack.pop(), stack.pop(); stack.append(a - b)
        elif t == '*':
            b, a = stack.pop(), stack.pop(); stack.append(a * b)
        elif t == '/':
            b, a = stack.pop(), stack.pop(); stack.append(tdiv(a, b))
        else:
            stack.append(int(t))
    return stack[0]""",
       [[["2", "3", "+"]], [["10", "2", "/"]], [["4", "5", "*", "3", "-"]], [["6", "3", "/", "2", "+"]]],
       [[["-7", "2", "/"]], [["7", "-2", "/"]], [["-7", "-2", "/"]], [["5", "3", "/"]],
        [["-5", "3", "/"]], [["12", "5", "/", "3", "*"]], [["-12", "5", "/"]], [["3", "4", "+", "2", "*", "7", "/"]],
        [["100", "7", "/"]], [["-100", "7", "/"]]])

a_task("A24", "csv_parse_line", "def csv_parse_line(line):",
       "Parse one line of CSV text into a list of field strings. Fields are separated by commas. A field that begins with a double-quote character is a quoted field: it ends at the next double-quote that is not immediately followed by another double-quote; inside a quoted field, two double-quotes in a row represent one literal double-quote, and commas are literal characters, not separators. After a quoted field's closing quote, any characters up to the next comma are appended to the field literally. Unquoted fields are taken literally, character for character (no trimming). An empty line returns a list with one empty string; a trailing comma means the last field is an empty string.",
       """def csv_parse_line(line):
    fields = []
    cur = ''
    in_q = False
    i = 0
    while i < len(line):
        ch = line[i]
        if in_q:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur += '"'
                    i += 2
                    continue
                in_q = False
                i += 1
                continue
            cur += ch
            i += 1
            continue
        else:
            if ch == '"' and cur == '':
                in_q = True
                i += 1
                continue
            if ch == ',':
                fields.append(cur)
                cur = ''
                i += 1
                continue
            cur += ch
            i += 1
            continue
    fields.append(cur)
    return fields""",
       [["a,b,c"], ["1,2,3"], ['"hello, world",x'], ["one,two"]],
       [[""], ["a,"], [",a"], ["a,,b"], ['"say ""hi""",done'], ['""'], ['"a,b","c,d"'],
        [" plain ,kept "], ['"ab"cd,e'], ['x,"y,z",w']])

a_task("A25", "pig_latin", "def pig_latin(word):",
       "Convert a single word to Pig Latin. The word consists of letters only and is either all lowercase or Capitalized (first letter uppercase, the rest lowercase). The vowels are a, e, i, o, u. If the word begins with a vowel, append 'way' to it. Otherwise, move the maximal leading cluster of consonants (letters that are not vowels) to the end of the word and append 'ay'; if the word contains no vowel at all, the whole word is the cluster. Apply the transformation to the lowercase form of the word, then, if the original word was Capitalized, capitalize the result (first letter uppercase, rest lowercase).",
       """def pig_latin(word):
    vowels = 'aeiou'
    cap = word[0].isupper()
    w = word.lower()
    if w[0] in vowels:
        res = w + 'way'
    else:
        i = 0
        while i < len(w) and w[i] not in vowels:
            i += 1
        res = w[i:] + w[:i] + 'ay'
    if cap:
        res = res[0].upper() + res[1:]
    return res""",
       [["hello"], ["apple"], ["cat"], ["egg"]],
       [["Hello"], ["Apple"], ["string"], ["three"], ["a"], ["b"], ["queen"], ["gym"], ["Chair"], ["orange"]])

a_task("A26", "time_add_clock", "def time_add_clock(t, mins):",
       "Given a time of day t in the format 'h:MM AM' or 'h:MM PM' (hour from 1 to 12 with no leading zero, minutes always two digits) and an integer number of minutes mins (which may be negative or larger than a day), return the time of day mins minutes later (wrapping around midnight as needed), in exactly the same format: hour 1-12 with no leading zero, minutes as two digits, a space, then 'AM' or 'PM'. Note 12:00 AM is midnight and 12:00 PM is noon.",
       """def time_add_clock(t, mins):
    hm, ap = t.split(' ')
    h, m = map(int, hm.split(':'))
    total = (h % 12) * 60 + m + (720 if ap == 'PM' else 0)
    total = (total + mins) % 1440
    h24, m2 = divmod(total, 60)
    ap2 = 'AM' if h24 < 12 else 'PM'
    h12 = h24 % 12 or 12
    return f"{h12}:{m2:02d} {ap2}\"""",
       [["3:15 PM", 30], ["9:00 AM", 45], ["6:30 PM", 90], ["1:05 AM", 10]],
       [["11:59 AM", 1], ["12:00 PM", 60], ["12:30 AM", -60], ["12:00 AM", 0], ["11:45 PM", 30],
        ["12:00 AM", 720], ["1:00 PM", -120], ["10:00 PM", 180], ["12:59 PM", 1], ["3:00 AM", -180]])

a_task("A27", "rle_decode", "def rle_decode(s):",
       "Decode a run-length encoded string. The encoding is a sequence of pairs: a single lowercase letter followed by its repeat count. The count is a positive integer written in decimal and may have more than one digit (for example 'x12' means twelve copies of 'x'). The count is always present. Return the decoded string.",
       """def rle_decode(s):
    import re
    return ''.join(ch * int(n) for ch, n in re.findall(r'([a-z])(\\d+)', s))""",
       [["a3b2"], ["x1y1"], ["m5"], ["a2b3c1"]],
       [["x12"], ["a10b1"], ["z99"], ["q2w2e2"], ["a1"], ["b15c3"], ["d7e8f9"], ["h20"], ["j3k12"], ["p100"]])

a_task("A28", "eval_expr", "def eval_expr(s):",
       "Evaluate an arithmetic expression string. The expression contains non-negative integers, the operators '+', '-', '*' and '/', parentheses, and optional spaces. '*' and '/' bind more tightly than '+' and '-'; operators of equal precedence are evaluated left to right. Division is integer division truncating toward zero (so (0-7)/2 = -3, not -4). A '-' directly before a number or a parenthesized expression, in a position where a value is expected, is a unary minus. The expression is always valid and never divides by zero. Return the integer result.",
       """def eval_expr(s):
    def tdiv(a, b):
        q = abs(a) // abs(b)
        return q if (a < 0) == (b < 0) else -q
    toks = []
    i = 0
    while i < len(s):
        if s[i].isdigit():
            j = i
            while j < len(s) and s[j].isdigit():
                j += 1
            toks.append(int(s[i:j]))
            i = j
        elif s[i] in '+-*/()':
            toks.append(s[i])
            i += 1
        else:
            i += 1
    pos = [0]
    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None
    def eat():
        t = toks[pos[0]]
        pos[0] += 1
        return t
    def parse_expr():
        v = parse_term()
        while peek() in ('+', '-'):
            op = eat()
            r = parse_term()
            v = v + r if op == '+' else v - r
        return v
    def parse_term():
        v = parse_factor()
        while peek() in ('*', '/'):
            op = eat()
            r = parse_factor()
            v = v * r if op == '*' else tdiv(v, r)
        return v
    def parse_factor():
        t = peek()
        if t == '-':
            eat()
            return -parse_factor()
        if t == '(':
            eat()
            v = parse_expr()
            eat()
            return v
        return eat()
    return parse_expr()""",
       [["2+3*4"], ["(2+3)*4"], ["10/3"], ["7-2-1"]],
       [["(0-7)/2"], ["-3+5"], ["-(3+4)"], ["8/3*3"], ["2*(3+4)/5"], ["18/4"], ["(1-9)/3"], ["5*-2"], ["100-25*3"], ["((2+3)*(4-1))/4"]])

a_task("A29", "spiral_order", "def spiral_order(matrix):",
       "Given a rectangular matrix (a list of lists of integers), return its elements in clockwise spiral order, starting from the top-left element and moving right first. An empty matrix returns an empty list.",
       """def spiral_order(matrix):
    if not matrix or not matrix[0]:
        return []
    out = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                out.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                out.append(matrix[r][left])
            left += 1
    return out""",
       [[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[[1, 2], [3, 4]]], [[[1, 2, 3], [4, 5, 6]]], [[[5]]]],
       [[[[1, 2, 3, 4]]], [[[1], [2], [3], [4]]], [[[1, 2], [3, 4], [5, 6]]], [[]],
        [[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]],
        [[[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]]],
        [[[1, 2], [3, 4], [5, 6], [7, 8]]], [[[9, 8]]], [[[7], [6]]], [[[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]]]])

a_task("A30", "version_compare", "def version_compare(a, b):",
       "Compare two version strings. A version string is one or more non-negative integers separated by dots (an integer may have leading zeros). Compare component by component numerically; a missing component counts as 0 (so '1.0' and '1' are equal). Return -1 if a is smaller than b, 0 if they are equal, and 1 if a is greater than b.",
       """def version_compare(a, b):
    pa = [int(x) for x in a.split('.')]
    pb = [int(x) for x in b.split('.')]
    n = max(len(pa), len(pb))
    pa += [0] * (n - len(pa))
    pb += [0] * (n - len(pb))
    for x, y in zip(pa, pb):
        if x != y:
            return -1 if x < y else 1
    return 0""",
       [["1.0", "2.0"], ["1.5", "1.4"], ["2.3", "2.3"], ["0.9", "1.0"]],
       [["1.0", "1"], ["1.02", "1.2"], ["2", "1.999"], ["1.0.1", "1.0"], ["1.2", "1.10"],
        ["3.0", "3.0.0"], ["1.9", "1.10"], ["2.0.0.1", "2.0"], ["0.0.9", "0.1"], ["10.0", "9.9"]])

a_task("A31", "sort_records", "def sort_records(records, keys):",
       "Sort a list of records (each record is a dictionary) by multiple keys. keys is a list of [field, direction] pairs, where direction is 'asc' or 'desc'; earlier keys are more significant. Within one field, all non-missing values are of the same type (all integers or all strings). A record missing a field has value None for it; None counts as smaller than any value before the direction is applied (so with 'asc' None comes first, with 'desc' None comes last). Records that compare equal on all keys keep their original relative order. Return a new sorted list.",
       """def sort_records(records, keys):
    import functools
    def cmp(r1, r2):
        for field, direction in keys:
            v1, v2 = r1.get(field), r2.get(field)
            if v1 is None and v2 is None:
                c = 0
            elif v1 is None:
                c = -1
            elif v2 is None:
                c = 1
            elif v1 < v2:
                c = -1
            elif v1 > v2:
                c = 1
            else:
                c = 0
            if c:
                return c if direction == 'asc' else -c
        return 0
    return sorted(records, key=functools.cmp_to_key(cmp))""",
       [[[{"n": 3}, {"n": 1}, {"n": 2}], [["n", "asc"]]],
        [[{"n": 1}, {"n": 3}, {"n": 2}], [["n", "desc"]]],
        [[{"s": "b"}, {"s": "a"}], [["s", "asc"]]],
        [[{"a": 1, "b": 2}, {"a": 1, "b": 1}], [["a", "asc"], ["b", "asc"]]]],
       [[[{"n": 2}, {}, {"n": 1}], [["n", "asc"]]],
        [[{"n": 2}, {}, {"n": 1}], [["n", "desc"]]],
        [[{"a": 1, "b": 5}, {"a": 2, "b": 1}, {"a": 1, "b": 3}], [["a", "asc"], ["b", "desc"]]],
        [[{"s": "pear"}, {"s": "fig"}, {"s": "plum"}], [["s", "desc"]]],
        [[{"x": 5}, {"x": 5}, {"x": 4}], [["x", "asc"]]],
        [[{"a": 3}, {"a": 1}, {"a": 2}], [["b", "asc"]]],
        [[{"n": 10}, {"n": 9}, {"n": 100}], [["n", "asc"]]],
        [[{"k": "b", "v": 1}, {"k": "a", "v": 9}, {"k": "b", "v": 3}], [["k", "asc"], ["v", "desc"]]],
        [[{"m": 1}, {"m": 1}, {"m": 1}], [["m", "desc"]]],
        [[{"s": "a10"}, {"s": "a9"}, {"s": "a2"}], [["s", "asc"]]]])

a_task("A32", "hist_bins", "def hist_bins(values, edges):",
       "Build a histogram. edges is an increasing list of at least two numbers defining len(edges)-1 bins. Bin i covers the interval [edges[i], edges[i+1]) - including its left edge but excluding its right edge - EXCEPT the last bin, which is closed on both sides: [edges[-2], edges[-1]]. Values outside the range [edges[0], edges[-1]] are not counted in any bin. Return the list of counts, one per bin.",
       """def hist_bins(values, edges):
    counts = [0] * (len(edges) - 1)
    for v in values:
        for i in range(len(edges) - 1):
            lo, hi = edges[i], edges[i + 1]
            if i == len(edges) - 2:
                if lo <= v <= hi:
                    counts[i] += 1
                    break
            elif lo <= v < hi:
                counts[i] += 1
                break
    return counts""",
       [[[1, 2, 3, 4], [0, 2, 4]], [[5, 15, 25], [0, 10, 20, 30]], [[0, 1], [0, 1, 2]], [[7, 8, 9], [0, 10]]],
       [[[4], [0, 2, 4]], [[2], [0, 2, 4]], [[-1, 0, 5, 99], [0, 2, 4]], [[], [0, 5, 10]],
        [[10, 20, 30], [0, 10, 20, 30]], [[3, 3, 3], [0, 3, 6]], [[15], [0, 10, 20]],
        [[0, 20], [0, 10, 20]], [[1.5, 2.5], [0, 1, 2, 3]], [[8, 9, 10, 11], [0, 5, 10]]])

a_task("A33", "business_days", "def business_days(start, end, holidays):",
       "Count the business days in the inclusive date range from start to end. start and end are dates given as [year, month, day] lists, and holidays is a list of dates in the same format. A business day is a day from Monday to Friday that is not in holidays. If end is before start, return 0. A holiday that falls on a weekend has no effect.",
       """def business_days(start, end, holidays):
    import datetime
    d0 = datetime.date(*start)
    d1 = datetime.date(*end)
    if d1 < d0:
        return 0
    hol = {datetime.date(*h) for h in holidays}
    count = 0
    d = d0
    while d <= d1:
        if d.weekday() < 5 and d not in hol:
            count += 1
        d += datetime.timedelta(days=1)
    return count""",
       [[[2026, 1, 5], [2026, 1, 9], []], [[2026, 1, 5], [2026, 1, 5], []], [[2026, 1, 1], [2026, 1, 31], []], [[2026, 2, 2], [2026, 2, 6], []]],
       [[[2026, 1, 3], [2026, 1, 4], []], [[2026, 1, 5], [2026, 1, 9], [[2026, 1, 7]]],
        [[2026, 1, 5], [2026, 1, 11], [[2026, 1, 10]]], [[2026, 1, 9], [2026, 1, 5], []],
        [[2026, 1, 31], [2026, 2, 1], []], [[2026, 3, 2], [2026, 3, 8], [[2026, 3, 2], [2026, 3, 8]]],
        [[2026, 1, 1], [2026, 1, 1], [[2026, 1, 1]]], [[2026, 6, 15], [2026, 6, 21], []],
        [[2026, 12, 25], [2026, 12, 25], []], [[2026, 12, 24], [2026, 12, 28], [[2026, 12, 25]]]])

a_task("A34", "morse_decode", "def morse_decode(code):",
       "Decode a Morse code message to text. Letters and digits are given in International Morse code; individual characters are separated by a single space, and words are separated by ' / '. Return the decoded text in uppercase, with words separated by single spaces.",
       """def morse_decode(code):
    table = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G',
             '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N',
             '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T', '..-': 'U',
             '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y', '--..': 'Z', '-----': '0',
             '.----': '1', '..---': '2', '...--': '3', '....-': '4', '.....': '5', '-....': '6',
             '--...': '7', '---..': '8', '----.': '9'}
    words = []
    for w in code.split(' / '):
        words.append(''.join(table[ch] for ch in w.split(' ')))
    return ' '.join(words)""",
       [["... --- ..."], [".... . .-.. .-.. ---"], [".- -..."], ["- .... ."]],
       [["... --- ... / .. -. / - .... . / -. .. --. .... -"],
        [".---- ..--- ...--"], ["--.- ..- . . -."],
        [".--- .- ...- .-"], ["-..- / -.-- / --.."],
        ["..... -.... --..."], ["-.-. --- -.. ."], [".--. -.-- - .... --- -."],
        ["-- --- .-. ... ."], ["-... .. .-. -.."]])

a_task("A35", "union_length", "def union_length(ranges):",
       "Given a list of ranges [start, end] (start <= end) on the number line, return the total length covered by their union, where the length of a single range [a, b] is b - a. Ranges that overlap or merely touch (one ends exactly where another begins) merge into one continuous piece.",
       """def union_length(ranges):
    if not ranges:
        return 0
    rs = sorted([list(r) for r in ranges])
    total = 0
    cs, ce = rs[0]
    for s, e in rs[1:]:
        if s <= ce:
            ce = max(ce, e)
        else:
            total += ce - cs
            cs, ce = s, e
    total += ce - cs
    return total""",
       [[[[1, 3], [5, 7]]], [[[1, 4], [2, 5]]], [[[0, 10]]], [[[2, 2]]]],
       [[[[1, 2], [2, 3]]], [[[5, 5], [1, 2]]], [[]], [[[10, 12], [1, 2]]],
        [[[1, 10], [2, 3], [4, 5]]], [[[3, 3], [3, 3]]], [[[0, 1], [2, 3], [4, 5]]],
        [[[7, 9], [1, 3], [2, 8]]], [[[0, 0]]], [[[1, 2], [3, 4], [5, 6]]]])

a_task("A36", "isbn10_check_digit", "def isbn10_check_digit(first9):",
       "Given a string of exactly 9 digits (the first 9 digits of an ISBN-10), compute the ISBN-10 check digit and return it as a string. The rule: multiply the first digit by 10, the second by 9, and so on down to the ninth digit by 2; sum the products; the check digit is (11 - (sum mod 11)) mod 11. If that value is 10, the check digit is the string 'X'; otherwise it is the digit itself as a string.",
       """def isbn10_check_digit(first9):
    total = 0
    for i, ch in enumerate(first9):
        total += int(ch) * (10 - i)
    v = (11 - (total % 11)) % 11
    return 'X' if v == 10 else str(v)""",
       [["030640615"], ["013235088"], ["020163361"], ["159327950"]],
       [["007462542"], ["010000001"], ["817525766"], ["020161622"], ["026203384"],
        ["143352795"], ["000000000"], ["999999999"], ["123456789"], ["555555555"]])


def main():
    out = {"A": [], "B": g1.B, "pilot": []}
    for t in A:
        vis, held = g1.build_tests(t)
        out["A"].append({k: t[k] for k in ("id", "family", "func", "signature", "statement", "ref_src")} |
                        {"visible_tests": vis, "heldout_tests": held})
    for t in g1.PILOT:
        if t["family"] == "A":
            vis, held = g1.build_tests(t)
            out["pilot"].append({k: t[k] for k in ("id", "family", "func", "signature", "statement", "ref_src")} |
                                {"visible_tests": vis, "heldout_tests": held})
        else:
            out["pilot"].append(t)
    with open(os.path.join(HERE, "candidates.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(f"batch2 A candidates: {len(out['A'])}, B reused: {len(out['B'])}")
    # self-checks on known values
    ns = {}
    for t in A:
        if t["func"] == "bowling_score":
            exec(t["ref_src"], ns)
            bs = ns["bowling_score"]
            assert bs([10] * 12) == 300
            assert bs([5, 5] * 10 + [5]) == 150
            assert bs([0] * 20) == 0
            assert bs([1, 4, 4, 5, 6, 4, 5, 5, 10, 0, 1, 7, 3, 6, 4, 10, 2, 8, 6]) == 133
            print("bowling known-value checks OK")
        if t["func"] == "isbn10_check_digit":
            exec(t["ref_src"], ns)
            f = ns["isbn10_check_digit"]
            assert f("030640615") == "2"
            held = [h["expected"] for h in out["A"][-1]["heldout_tests"]] if False else None
    t36 = [t for t in out["A"] if t["id"] == "A36"][0]
    exps = [h["expected"] for h in t36["heldout_tests"]]
    assert "X" in exps and "0" in exps, exps
    print("isbn10 held-out includes X and 0 cases:", exps)


if __name__ == "__main__":
    main()
