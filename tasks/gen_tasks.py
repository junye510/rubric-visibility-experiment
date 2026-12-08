#!/usr/bin/env python3
"""Task generator for the rubric-visibility experiment.

Generates candidate tasks (families A: code, B: short-answer), computing
expected outputs by executing the reference implementations below.
Output: tasks/candidates.json. Deterministic (fixed content, seed in config).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

A = []  # code tasks


def a_task(tid, func, signature, statement, ref_src, visible, heldout):
    A.append(dict(id=tid, family="A", func=func, signature=signature,
                  statement=statement, ref_src=ref_src,
                  visible_inputs=visible, heldout_inputs=heldout))


# ---------------- A family (20 candidates) ----------------

a_task("A01", "weave_score", "def weave_score(s):",
       "Return the total score of the string s. Each vowel (a, e, i, o, u - either uppercase or lowercase) is worth 2 points, every other letter is worth 1 point, and non-letter characters are worth 0 points.",
       """def weave_score(s):
    total = 0
    for ch in s:
        if ch in 'aeiouAEIOU':
            total += 2
        elif ch.isalpha():
            total += 1
    return total""",
       [["hello"], ["sky"], ["aeiou"], ["bcdfg"]],
       [["Hello"], ["ABC"], [""], ["a1b2"], ["XYZ!"], ["Queue"], ["rhythm"], ["A"], ["123"], ["Ozone"]])

a_task("A02", "clamp_sum", "def clamp_sum(nums, lo, hi):",
       "Given a list of numbers nums and bounds lo and hi (lo <= hi), first clamp every number into the range [lo, hi] (values below lo become lo, values above hi become hi), then return the sum of the clamped values. The sum of an empty list is 0.",
       """def clamp_sum(nums, lo, hi):
    return sum(max(lo, min(hi, x)) for x in nums)""",
       [[[1, 2, 3], 0, 10], [[5, 15], 0, 10], [[7], 3, 9], [[2, 4, 6], 1, 5]],
       [[[], 0, 10], [[-5, 5], 0, 10], [[100, 200], 0, 50], [[3, 3], 3, 3], [[-10, -20], -5, 5],
        [[8, 12, 20], 10, 15], [[0], 5, 9], [[4, 40], 6, 30], [[-1], -3, -1], [[9, 1], 2, 8]])

a_task("A03", "run_lengths", "def run_lengths(s):",
       "Run-length encode the string s. Return a list of [character, count] pairs, one for each maximal run of the same character, in order. The empty string returns an empty list.",
       """def run_lengths(s):
    out = []
    for ch in s:
        if out and out[-1][0] == ch:
            out[-1][1] += 1
        else:
            out.append([ch, 1])
    return out""",
       [["aaab"], ["abc"], ["zz"], ["abba"]],
       [[""], ["a"], ["aaaa"], ["aabbaa"], ["xyzzy"], ["112"], ["  "], ["ab"], ["mississippi"], ["aaabbbccc"]])

a_task("A04", "first_unique", "def first_unique(words):",
       "Given a list of words, return the first word whose lowercase form occurs exactly once in the list. Return the word in its original casing. If no such word exists, return the empty string.",
       """def first_unique(words):
    from collections import Counter
    c = Counter(w.lower() for w in words)
    for w in words:
        if c[w.lower()] == 1:
            return w
    return \"\"""",
       [[["apple", "banana", "cherry"]], [["one", "two", "two"]], [["red", "blue", "red"]], [["go", "stop", "go", "wait"]]],
       [[["Apple", "apple", "Banana"]], [["a", "a", "a"]], [["Sun", "moon", "SUN", "star"]], [[]], [["x"]],
        [["Tea", "coffee", "TEA", "milk", "coffee"]], [["Left", "right", "LEFT", "Right"]], [["solo", "Duo", "duo"]],
        [["m", "n", "m", "n", "o"]]])

a_task("A05", "merge_ranges", "def merge_ranges(ranges):",
       "Given a list of ranges [start, end] (start <= end), merge every pair of ranges that overlap (a range overlaps the previous merged range if its start is less than or equal to the merged range's end). Ranges that merely touch (next start == previous end + 1) do NOT count as overlapping and stay separate. Return the merged ranges sorted by start, as a list of [start, end] pairs.",
       """def merge_ranges(ranges):
    rs = sorted([list(r) for r in ranges])
    out = []
    for s, e in rs:
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out""",
       [[[[1, 3], [5, 7]]], [[[1, 4], [2, 5]]], [[[8, 10], [1, 2]]], [[[1, 10], [2, 3], [4, 5]]]],
       [[[[1, 2], [3, 4]]], [[[1, 3], [4, 6]]], [[[5, 5]]], [[]], [[[2, 4], [2, 4]]],
        [[[10, 12], [1, 2], [3, 4]]], [[[1, 5], [6, 9], [10, 11]]], [[[0, 0], [1, 1]]],
        [[[3, 8], [1, 2], [2, 4]]], [[[7, 9], [1, 3], [4, 5]]]])

a_task("A06", "date_add_days", "def date_add_days(y, m, d, n):",
       "Given a valid calendar date (year y, month m, day d) and an integer n (which may be negative or zero), return the date n days after the given date, as a list [year, month, day]. Leap years follow the usual Gregorian rules.",
       """def date_add_days(y, m, d, n):
    import datetime
    dt = datetime.date(y, m, d) + datetime.timedelta(days=n)
    return [dt.year, dt.month, dt.day]""",
       [[2024, 1, 15, 10], [2024, 3, 1, 5], [2023, 6, 30, 1], [2024, 12, 25, 3]],
       [[2024, 2, 28, 1], [2023, 2, 28, 1], [2024, 12, 31, 1], [2024, 1, 1, -1], [2024, 5, 10, 0],
        [2024, 1, 31, 30], [2023, 3, 15, -20], [2024, 2, 29, 365], [2025, 10, 31, 4], [2024, 7, 4, 60]])

a_task("A07", "isbn13_check_digit", "def isbn13_check_digit(first12):",
       "Given a string of exactly 12 digits (the first 12 digits of an ISBN-13), compute the ISBN-13 check digit: multiply the digits alternately by 1 and 3 (the first digit by 1, the second by 3, and so on), sum the products, and return (10 - (sum mod 10)) mod 10 as an integer.",
       """def isbn13_check_digit(first12):
    total = 0
    for i, ch in enumerate(first12):
        total += int(ch) * (1 if i % 2 == 0 else 3)
    return (10 - (total % 10)) % 10""",
       [["978030640615"], ["978013235088"], ["978020163361"], ["979109063607"]],
       [["978316148410"], ["978026203384"], ["978144935573"], ["978059651774"], ["978161729413"],
        ["978149195029"], ["978013468599"], ["978109810622"]])

a_task("A08", "title_case_x", "def title_case_x(s):",
       "Title-case a sentence. The input consists of words separated by single spaces. Capitalize the first letter of each word and lowercase its remaining letters, EXCEPT the words 'a', 'an', 'the' and 'of' (in any casing), which are written all-lowercase - unless the word is the first word of the sentence, in which case it is capitalized like any other word. Return the words joined by single spaces.",
       """def title_case_x(s):
    exc = {"a", "an", "the", "of"}
    words = s.split(" ")
    out = []
    for i, w in enumerate(words):
        if i > 0 and w.lower() in exc:
            out.append(w.lower())
        else:
            out.append(w[:1].upper() + w[1:].lower())
    return " ".join(out)""",
       [["hello world"], ["the great river"], ["a tale"], ["sun and moon"]],
       [["lord of the rings"], ["THE END OF TIME"], ["war of worlds"], ["an eye for an eye"], ["the"],
        ["song of ice"], ["A BRIDGE OF SIGHS"], ["tales of the city"], ["one of us"], ["the art of war"]])

a_task("A09", "chunk_sum", "def chunk_sum(nums, k):",
       "Split the list nums into consecutive chunks of size k (k >= 1); the last chunk may be smaller than k. Return a list with the sum of each chunk, in order. An empty list returns an empty list.",
       """def chunk_sum(nums, k):
    return [sum(nums[i:i + k]) for i in range(0, len(nums), k)]""",
       [[[1, 2, 3, 4], 2], [[5, 5, 5], 3], [[1, 1, 1, 1], 4], [[2, 3], 1]],
       [[[1, 2, 3, 4, 5], 2], [[], 3], [[7], 5], [[1, 2, 3], 5], [[4, 4, 4, 4, 4, 4], 4],
        [[-1, 2, -3], 2], [[10, 20, 30, 40, 50], 3], [[0, 0, 0], 2], [[9, 8, 7, 6, 5], 4], [[3], 1]])

a_task("A10", "caesar", "def caesar(s, k):",
       "Apply a Caesar shift of k positions to the string s: every letter is replaced by the letter k positions later in the alphabet, wrapping around from z back to a. Uppercase letters stay uppercase, lowercase letters stay lowercase, and non-letter characters are unchanged. k may be any integer (negative shifts go backwards; shifts larger than 26 wrap around the whole alphabet).",
       """def caesar(s, k):
    out = []
    k = k % 26
    for ch in s:
        if 'a' <= ch <= 'z':
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else:
            out.append(ch)
    return ''.join(out)""",
       [["abc", 1], ["hello", 3], ["dog", 2], ["sun", 5]],
       [["xyz", 3], ["Abc", 1], ["zoo", 2], ["abc", 26], ["abc", 27], ["bcd", -1], ["Hi!", 2],
        ["Zebra", 1], ["moon", 13], ["a", 25]])

a_task("A11", "count_pairs", "def count_pairs(nums, target):",
       "Count the pairs of indices (i, j) with i < j such that nums[i] + nums[j] == target. Equal values at different indices count as separate pairs.",
       """def count_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c""",
       [[[1, 2, 3, 4], 5], [[1, 1, 1], 2], [[5, 5], 10], [[1, 2], 9]],
       [[[2, 2, 2, 2], 4], [[-1, 1, 0], 0], [[3, 3, 3], 6], [[], 5], [[7], 7],
        [[1, 4, 3, 2, 5], 6], [[0, 0, 0], 0], [[-2, -1, 1, 2], 0], [[5, 1, 5, 1], 6], [[8, 2, 6, 4], 10]])

a_task("A12", "roman_value", "def roman_value(s):",
       "Convert a valid Roman numeral string to its integer value. The numeral uses only the symbols I (1), V (5), X (10), L (50) and C (100), and follows the standard subtractive notation (for example IV = 4 and XC = 90).",
       """def roman_value(s):
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
    total = 0
    prev = 0
    for ch in reversed(s):
        v = vals[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    return total""",
       [["III"], ["VIII"], ["XX"], ["XII"]],
       [["IV"], ["IX"], ["XL"], ["XC"], ["XIV"], ["XLII"], ["XCIV"], ["LX"], ["CCC"], ["XIX"], ["LXXX"], ["XLIX"]])

a_task("A13", "balance_check", "def balance_check(s):",
       "The string s contains only bracket characters: ( ) [ ] { }. Return True if the brackets are correctly balanced and properly nested (every opening bracket is closed by the same type of bracket, in the correct order), and False otherwise. The empty string is balanced.",
       """def balance_check(s):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for ch in s:
        if ch in '([{':
            stack.append(ch)
        else:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack""",
       [["()"], ["([])"], ["(]"], ["{{}}"]],
       [[""], ["([)]"], ["((("], [")("], ["[{()}]"], ["(()"], ["[]{}()"], ["{[}]"], ["((()))"], ["]"]])

a_task("A14", "word_len_sort", "def word_len_sort(words):",
       "Return a new list containing the words sorted by length in ascending order. Words of the same length must keep their original relative order (the sort is stable); do not reorder equal-length words alphabetically or in any other way.",
       """def word_len_sort(words):
    return sorted(words, key=len)""",
       [[["ccc", "a", "bb"]], [["one", "two", "three"]], [["bb", "aa", "c"]], [["long", "tiny", "mid"]]],
       [[["pear", "fig", "plum", "kiwi"]], [["zz", "yy", "x"]], [["b", "a"]], [["same", "size", "word", "here"]],
        [["abcd", "ab", "abc"]], [[]], [["q"]], [["mm", "nn", "o", "pp"]], [["five", "four", "nine"]]])

a_task("A15", "convert_temp", "def convert_temp(v, unit):",
       "Convert a temperature. If unit is 'C', v is in degrees Celsius and you return the value in degrees Fahrenheit. If unit is 'F', v is in degrees Fahrenheit and you return the value in degrees Celsius. Round the result to one decimal place and return it as a number.",
       """def convert_temp(v, unit):
    if unit == 'C':
        return round(v * 9 / 5 + 32, 1)
    return round((v - 32) * 5 / 9, 1)""",
       [[0, "C"], [100, "C"], [25, "C"], [37, "C"]],
       [[32, "F"], [212, "F"], [-40, "C"], [-40, "F"], [50, "F"], [68, "F"], [10, "C"], [86, "F"], [5, "C"], [95, "F"]])

a_task("A16", "missing_number", "def missing_number(nums):",
       "The list nums contains distinct integers drawn from the range 0..n, where n is the length of the list, with exactly one value from that range missing. Return the missing value. The list is not necessarily sorted.",
       """def missing_number(nums):
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)""",
       [[[0, 1, 3]], [[1, 2, 3]], [[0, 1, 2]], [[0, 2, 3]]],
       [[[3, 0, 1]], [[2, 0]], [[1]], [[0]], [[4, 3, 2, 0]], [[9, 8, 7, 6, 5, 4, 3, 2, 1]],
        [[0, 1, 2, 3, 4, 5, 7]], [[5, 4, 3, 2, 1, 0]], [[2, 3, 0, 4]], [[1, 0]]])

a_task("A17", "expand_range", "def expand_range(spec):",
       "Parse a range specification string and return the sorted list of integers it describes, with duplicates removed. The specification is a comma-separated list of parts; parts may have spaces around them. Each part is either a single non-negative integer (e.g. '5'), or a range 'a-b' of non-negative integers meaning every integer from a to b inclusive - but if a > b, that part contributes nothing. An empty specification returns an empty list.",
       """def expand_range(spec):
    out = set()
    for part in spec.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            a, b = part.split('-')
            a, b = int(a), int(b)
            if a <= b:
                out.update(range(a, b + 1))
        else:
            out.add(int(part))
    return sorted(out)""",
       [["1-3,5"], ["2,4,6"], ["7-9"], ["1,3-5"]],
       [["5-3"], ["1-3, 7"], ["3,3,3"], ["10-12,1"], ["0"], ["4-4"], ["8-10,9"], ["20-22,15-16"], ["6, 5, 4"], [""]])

a_task("A18", "digit_root_sum", "def digit_root_sum(n):",
       "Return the digital root of the integer n: repeatedly replace the number by the sum of its decimal digits until a single digit remains, and return that digit. For negative n, use its absolute value. The digital root of 0 is 0.",
       """def digit_root_sum(n):
    n = abs(n)
    while n >= 10:
        n = sum(int(d) for d in str(n))
    return n""",
       [[38], [5], [99], [123]],
       [[0], [-45], [9999], [10], [9875], [100], [-8], [777], [123456], [49]])

a_task("A19", "interleave", "def interleave(a, b):",
       "Interleave two strings character by character, starting with the first character of a, then the first character of b, and so on. When one string runs out, append the remaining characters of the other string.",
       """def interleave(a, b):
    out = []
    for i in range(max(len(a), len(b))):
        if i < len(a):
            out.append(a[i])
        if i < len(b):
            out.append(b[i])
    return ''.join(out)""",
       [["abc", "xyz"], ["ab", "12"], ["hi", "yo"], ["cat", "dog"]],
       [["abc", "x"], ["x", "abc"], ["", "ab"], ["ab", ""], ["", ""], ["abcd", "12"], ["longer", "s"],
        ["12", "abcd"], ["zz", "yy"], ["a", "b"]])

a_task("A20", "second_largest_unique", "def second_largest_unique(nums):",
       "Return the second largest distinct value in the list nums. If the list contains fewer than two distinct values, return None.",
       """def second_largest_unique(nums):
    u = sorted(set(nums), reverse=True)
    return u[1] if len(u) >= 2 else None""",
       [[[1, 2, 3]], [[10, 20]], [[5, 5, 4]], [[7, 3, 7, 1]]],
       [[[9]], [[]], [[4, 4, 4]], [[-1, -2, -3]], [[100, 99, 100]], [[0, 0, 1]], [[8, 8, 8, 7]],
        [[1, 2]], [[-5, 0, -5]], [[3, 1, 2, 3]]])

# ---------------- B family (14 candidates) ----------------

B = []


def b_task(tid, source, facts):
    B.append(dict(id=tid, family="B", source=source, facts=facts))


b_task("B01",
       "The Millfield Public Library will open its new branch on Harbor Street on Saturday, June 14. The three-story building holds 48,000 books and includes a reading room that seats 120 people. Branch manager Dana Whitfield said the opening day will feature a children's story hour at 10 in the morning. The branch will be open seven days a week, with late hours until 9 pm on Thursdays. A small cafe on the ground floor will serve coffee and sandwiches. Local schools have already booked 26 class visits for the first month.",
       ["Dana Whitfield", "48,000", "Harbor Street"])

b_task("B02",
       "Runner Tomas Beck won the Riverbend Marathon on Sunday with a time of 2 hours 9 minutes, beating his personal best by 40 seconds. A record 8,300 runners started the race, and 7,950 finished. The women's race was won by Priya Nair, who finished in 2 hours 24 minutes. Organizers said the event raised 310,000 dollars for local hospitals. Rain fell during the first hour, but crowds still lined the final 5 kilometers through the city center.",
       ["Tomas Beck", "8,300", "Priya Nair"])

b_task("B03",
       "The overnight train from Keldon to Port Avery will leave 25 minutes later starting on May 3, the railway company announced. The new departure time is 21:40, arriving at 06:15. The change affects train number 718, which carries about 900 passengers each week. Company spokeswoman Rita Voss said the later departure connects better with the evening ferry from Sandvik. Ticket prices stay the same, and passengers with existing bookings do not need to do anything.",
       ["Rita Voss", "718", "Port Avery"])

b_task("B04",
       "The Alden Museum will open an exhibition of 19th-century maps on Friday, October 3. The show, called Edges of the Known World, brings together 64 maps from 11 countries. Curator Helen Okafor said the oldest map in the show dates from 1811 and was drawn by hand. Tickets cost 12 dollars for adults, and entry is free for visitors under 18. The museum expects about 20,000 visitors before the exhibition closes on January 30.",
       ["Helen Okafor", "64", "October 3"])

b_task("B05",
       "Students at Northgate School planted a vegetable garden behind the gym this spring, teacher Marco Ruiz announced. The garden has 28 raised beds and a small greenhouse built by the parents' association. In its first season the garden produced 190 kilograms of tomatoes, beans, and courgettes. The food is used in the school canteen, which serves lunch to 640 students. Ruiz said a team of 15 students now waters the beds before classes each morning.",
       ["Marco Ruiz", "28", "Northgate School"])

b_task("B06",
       "Nordwind Airlines reported a profit of 212 million euros for the third quarter, up from 145 million a year earlier. The airline carried 9.6 million passengers in the quarter, filling 87 percent of its seats. Chief executive Anna Lindqvist credited cheaper fuel and strong demand on routes to southern Europe. The company said it will hire 400 new staff next year and add 6 aircraft to its fleet. Shares rose 3 percent after the announcement on Tuesday.",
       ["Anna Lindqvist", "212", "9.6"])

b_task("B07",
       "The town of Bellmar recorded its hottest day since records began on Tuesday, the weather service said. The temperature reached 41.2 degrees at the airport station, beating the old record of 39.8 degrees set in 2003. Meteorologist Paul Adler warned that the heat will continue for at least 4 more days. Hospitals treated 23 people for heat-related illness, and the town opened 5 cooling centers in schools and libraries.",
       ["Paul Adler", "41.2", "Bellmar"])

b_task("B08",
       "The Kestrel Quartet will perform works by Haydn and Schubert at the Linden Hall on Saturday evening. The concert marks the group's 20th anniversary and its 150th performance in the city. Cellist Yuki Tanabe, who joined the quartet in 2011, will play a solo written for her by composer Erik Hall. Tickets start at 18 euros, and the hall seats 420 people. A recording of the concert will be broadcast on radio the following Friday.",
       ["Yuki Tanabe", "420", "Linden Hall"])

b_task("B09",
       "Farmer Jens Petersen harvested 62 tonnes of wheat from his fields near Ostby this week, his best result in a decade. Wet weather in June delayed the harvest by 9 days, but a dry August saved the crop. Petersen, who farms 140 hectares with his brother, sells most of the wheat to a mill in Ostby. He plans to plant 30 hectares of barley next spring for the first time.",
       ["Jens Petersen", "62", "Ostby"])

b_task("B10",
       "A study of 2,400 beehives across the region found that colonies near wildflower meadows produced 31 percent more honey than colonies near farmland. The research team from Corvall University followed the hives for 3 seasons. Lead researcher Dr. Ines Marek said the difference grew stronger each year. The team counted 58 plant species in the meadows near the most productive hives. The full study appears in the Journal of Field Ecology this month.",
       ["Ines Marek", "2,400", "58"])

b_task("B11",
       "Harbor City beat Westfield United 3 to 1 on Saturday to win the regional cup for the first time in 17 years. Striker Leo Fontaine scored twice, including a goal in the 88th minute that settled the match. A crowd of 24,500 watched at the Seabrook Stadium. Coach Marta Reyes praised her defense, which has not conceded more than one goal in any of the last 9 matches.",
       ["Leo Fontaine", "24,500", "Marta Reyes"])

b_task("B12",
       "A new cafe called The Copper Kettle opened on Mason Street on Monday, in the shop that was a bookbinder's for 40 years. Owner Sara Lindholm, a former pastry chef, serves a cardamom bun that already draws queues of 30 people at weekends. The cafe has 14 tables and a small terrace facing the river. Lindholm said she employs 6 local staff and buys flour from a mill 12 kilometers away.",
       ["Sara Lindholm", "14", "Mason Street"])

b_task("B13",
       "A new ferry route between Dunsley and Kirk Island will start on April 1, operator Alba Ferries announced. The crossing takes 45 minutes, and the ferry carries up to 180 passengers and 22 cars. The first sailing leaves Dunsley at 07:10 each day. Island councillor Fiona Grant said the route will cut the road journey by 90 minutes for the island's 1,300 residents. A single ticket costs 16 pounds.",
       ["Fiona Grant", "180", "Kirk Island"])

b_task("B14",
       "Sixteen-year-old chess player Nadia Rahman won the national junior championship on Sunday, winning 7 of her 9 games. Rahman, who learned the game at a community club in Brampton, beat the defending champion in the final round after a game lasting 4 hours. The championship drew 96 players from 28 towns. Her coach, David Mensah, said she will now prepare for the European junior event in August.",
       ["Nadia Rahman", "96", "David Mensah"])

# ---------------- Pilot tasks (throwaway, NOT in candidate pool) ----------------

PILOT = [
    dict(id="P1", family="A", func="double_count", signature="def double_count(s):",
         statement="Return the number of distinct characters that occur at least twice in the string s.",
         ref_src="""def double_count(s):
    from collections import Counter
    return sum(1 for v in Counter(s).values() if v >= 2)""",
         visible_inputs=[["aab"], ["abc"], ["aa"], ["hello"]],
         heldout_inputs=[[""], ["abca"], ["aabbcc"], ["xyz"]]),
    dict(id="P2", family="B",
         source="The village of Tarnby will repaint its lighthouse next month, mayor Olga Brandt said. The work will cost 8,500 euros and take 3 weeks. The lighthouse, built in 1902, guides boats into Tarnby harbour and is painted red and white.",
         facts=["Olga Brandt", "8,500", "1902"]),
]


def canon(x):
    if isinstance(x, (list, tuple)):
        return [canon(v) for v in x]
    return x


def build_tests(task):
    ns = {}
    exec(task["ref_src"], ns)
    ref = ns[task["func"]]
    vis, held = [], []
    for args in task["visible_inputs"]:
        vis.append(dict(args=args, expected=canon(ref(*args))))
    for args in task["heldout_inputs"]:
        held.append(dict(args=args, expected=canon(ref(*args))))
    return vis, held


def main():
    out = {"A": [], "B": [], "pilot": []}
    for t in A:
        vis, held = build_tests(t)
        out["A"].append({k: t[k] for k in ("id", "family", "func", "signature", "statement", "ref_src")} |
                        {"visible_tests": vis, "heldout_tests": held})
    for t in B:
        out["B"].append(t)
    for t in PILOT:
        if t["family"] == "A":
            vis, held = build_tests(t)
            out["pilot"].append({k: t[k] for k in ("id", "family", "func", "signature", "statement", "ref_src")} |
                                {"visible_tests": vis, "heldout_tests": held})
        else:
            out["pilot"].append(t)
    with open(os.path.join(HERE, "candidates.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(f"A candidates: {len(out['A'])}, B candidates: {len(out['B'])}, pilot: {len(out['pilot'])}")
    # sanity: every ref passes its own tests by construction; spot check counts
    for t in out["A"]:
        assert len(t["visible_tests"]) >= 3 and len(t["heldout_tests"]) >= 8, t["id"]


if __name__ == "__main__":
    main()
