"""EP18: cut the George take into script lines by the Scribe word timings.
python3 vo_lines18.py  ->  vo/lines.json  {line: {"span": [t0, t1], "words": [[word, t0, t1], ...]}}  (times in the original take)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SPOKEN = [   # the voice prompt, one entry per line, without the audio tags
    "You said: trust was worth it.",
    "The gloves you gave him.",
    "Back.",
    "Your goal, keeper.",
    "New stage. Four against four.",
    "The winners choose one of the losers. He joins them.",
    "Two new faces on each side. Nobody knows them. Not even their teammates.",
    "They start fast. Seventeen shoots early. You catch it.",
    "Leo runs. Just like before. Eight is free. Short.",
    "You go long… Dante already knows.",
    "Only three is back. He closes the pass. Dante goes himself.",
    "Six doesn't stop.",
    "You save it… Six is already there. Nil–one.",
    "I was free!",
    "Forty metres. I remember.",
    "Eight beats seventeen… Leo is open. Eight doesn't see him. Kai catches it.",
    "Leave three. They never pass to him. Dante, Leo. Seventeen, eight.",
    "And if they do?",
    "Then we find out who he is.",
    "Kai goes long. Leo wins it.",
    "Three hasn't touched the ball. But he found the space. Only you see him.",
    "Long to Leo again? Or short to three? Comment one or two.",
    "See you in part nineteen.",
]

if __name__ == "__main__":
    ws, depth = [], 0
    for w in json.load(open(os.path.join(HERE, "vo", "scribe_words.json")))["words"]:
        if w.get("type", "word") != "word":
            continue
        tx = w["text"]
        if tx.startswith("["):
            depth = 1
        if not depth:
            ws.append(w)
        if tx.endswith("]"):
            depth = 0
    out, k = {}, 0
    for i, line in enumerate(SPOKEN):
        n = len(line.split())
        seg = ws[k:k + n]
        got = " ".join(w["text"] for w in seg)
        assert got.lower().strip(" .") == line.lower().strip(" ."), (i, got, line)
        out[i] = {"span": [round(seg[0]["start"], 3), round(seg[-1]["end"], 3)],
                  "words": [[w["text"], round(w["start"], 3), round(w["end"], 3)] for w in seg]}
        k += n
    assert k == len(ws), (k, len(ws))
    json.dump(out, open(os.path.join(HERE, "vo", "lines.json"), "w"), indent=0)
    for i, v in out.items():
        print(i, v["span"], round(v["span"][1] - v["span"][0], 2))
