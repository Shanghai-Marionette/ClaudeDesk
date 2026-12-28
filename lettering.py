"""Balanced dialogue wrapping based on the width of rendered text."""

import re

OPEN = "（［【《〈「『“‘([{"
CLOSE = "、，。！？：；）］】》〉」』”’…,.!?;:%)]}"
PAUSE = "，。！？：；、,.!?;:…"
SAMPLE = "让我先把问题理清楚，再陪你拆成小步骤。"


def balanced(text, measure, width):
    result = []
    for paragraph in text.splitlines():
        s = paragraph.strip()
        if not s:
            result.append("")
            continue
        if measure(s) <= width:
            result.append(s)
            continue
        tokens = re.findall(r"[a-zA-Z0-9]+(?:[’'./_-][a-zA-Z0-9]+)*%?|\s+|.", s)
        units = []
        for t in tokens:
            if measure(t) > width:
                units.extend(t)
            else:
                units.append(t)
        # Keep punctuation with its neighbour, including paired Chinese quotes.
        groups = []
        for u in units:
            if (
                groups
                and (u[0] in CLOSE or groups[-1][-1] in OPEN or u.isspace())
                and measure((groups[-1] + u).strip()) <= width
            ):
                groups[-1] += u
            else:
                groups.append(u)
        n = len(groups)
        costs = [float("inf")] * n + [0.0]
        ends = [0] * n
        for i in reversed(range(n)):
            piece = ""
            for j in range(i, n):
                piece += groups[j]
                line = piece.strip()
                size = measure(line)
                if size > width and j > i:
                    break
                penalty = (
                    0 if j == n - 1 else (-0.18 if line and line[-1] in PAUSE else 0.04)
                )
                if len(line.rstrip(CLOSE)) < 2 and n > 1:
                    penalty += 2
                score = costs[j + 1] + 1 + ((width - size) / width) ** 2 + penalty
                if score < costs[i]:
                    costs[i] = score
                    ends[i] = j + 1
        i = 0
        while i < n:
            result.append("".join(groups[i : ends[i]]).strip())
            i = ends[i]
    return result or [""]
