"""Kahaniverse: a Hindi story of 9 to 15 minutes from one premise, in the Kahani Studio script format.

A story needs no facts looked up, but it does need to know its viewers: study() reads which titles of this kind people
really click on YouTube, and the plan is built from six ideas of which the hardest to guess is taken.
Every paragraph is a list of lines, each with who says it (the narrator or a person of the story) and the feeling, so
voice.py can give each person a voice. A line is written in Devanagari (what the voice reads) and, word for word, in
Roman Hinglish (what the viewer reads and what the word aligner listens for). In parts/: hindi.json maps every Roman
paragraph to its Devanagari one, lines.json to its speakers, cast.json holds the people: sex, age, look and voice.
Every chapter is read once more by an editor who cuts what is dull or told too early.
"""
import json
import os
import re

import writer
from write import repeats

SPOKEN = int(os.getenv("HINDI_WPM", "140"))  # Devanagari words a minute in the narrator's calm pace
WORDS = int(os.getenv("WORDS_PER_BEAT", "16"))  # one picture for every sentence or two
FEELS = ("calm", "tense", "sad", "angry", "scared", "happy", "shocked", "loving", "cold")
FRAMES = {"close": "close up of the face", "medium": "medium shot from the waist up", "wide": "wide shot of the place",
          "hands": "close up of the hands and the object", "behind": "seen from behind over the shoulder",
          "object": "close up of the object, nobody in the picture"}

GENRES = {
    "betrayal": "dhokha: someone trusted (a brother, a friend, a partner, a son) betrays, and the truth comes back",
    "amiri-garibi": "amiri garibi: a rich and a poor life meet; pride, kindness and what money cannot buy",
    "mehnat": "mehnat: a poor person rises to crores by years of honest hard work, step by believable step",
    "zid": "zid aur suspense: a stubborn habit or secret that nobody understands, until the end explains it",
    "pyar": "pyar aur qurbani: love and sacrifice inside a family or between two people, told with restraint",
}

PITCH = """Title of a Hindi story video for the channel Kahaniverse: {title}
Premise: {premise}
Kind of story: {genre}
{study}
Give six different stories this title could tell. In each, somebody hides something, and the viewer learns it only at
the end. Not the first idea that comes to mind: no illness revealed in a hospital, no letter found after a death, no
rich man who was a beggar in disguise. The secret must be a small, concrete thing (an object, a habit, a place, an
amount) that the viewer sees early and understands wrongly.
Return JSON: {{"ideas": [{{"secret": "...", "seen_early_as": "what the viewer wrongly believes", "end": "...",
"first_picture": "the strangest moment, which opens the video"}}]}} with six ideas."""

OUTLINE = """Plan a {minutes} minute Hindi story video for the YouTube channel Kahaniverse.
Title: {title}
Kind of story: {genre}
Six ideas for it: {ideas}
Take the one whose end is the hardest to guess and hurts the most, and build only that.
It is fiction, set in today's India or Pakistan in an ordinary town or village, with people who feel real.
Four acts in {n} chapters:
1. The hook: the strangest moment of the story, shown with no explanation. It raises the one question of the video.
2. The trouble: someone wants something and is stopped. Each try costs more. A clue is shown and read wrongly.
3. The turn: the viewer thinks the answer is known, and it is wrong. A choice that cannot be taken back.
4. The answer: the clue is seen again and now means something else. One quiet last line.
(With more chapters the trouble and the turn get the extra ones; with two, the hook and the trouble share the first,
the turn and the answer the second.)
The story must give what the title promises, by its end and not before.
Every chapter ends on something open: a door that opens, a call that is not answered, a sentence cut short.
The hook line goes on screen for the whole video, like "Chacha har raat 10 ROTIYAN kyun jalate the?": a question in
Roman Hinglish, under 55 characters, one or two key words in capitals.
People: two to four, no more, with first names that sound different. For each: "sex" (man, woman, boy or girl),
"age" as a number, "look" in English (face, hair, build), "clothes" in English with colours. Men and boys wear men's
clothes (kurta pyjama, shirt and trousers), women and girls women's (saree, salwar kameez with dupatta). Nobody wears
the main colour of somebody else. "voice" in English: how the person sounds ("weak, slow voice of an old man").
The thumbnail gets a picture of its own: the most painful or strangest moment, one face very close, the feeling plain
on it, in English, no writing in it, tall like a phone screen.
Return JSON: {{"hook": "...", "thumb": "2 to 4 Roman Hinglish words", "thumb_who": "one name", "thumb_picture": "...",
"question": "...", "clue": "what is shown early and read wrongly", "twist": "...", "moral": "...",
"cast": [{{"name": "...", "sex": "...", "age": 60, "look": "...", "clothes": "...", "voice": "..."}}],
"places": [{{"name": "...", "look": "English description of the place, its light and its colours"}}],
"chapters": [{{"title": "Roman Hinglish", "card": "2 to 4 words", "brief": "what happens in it and what stays open at
its end"}}]}}"""

LINES = """Return JSON: {{"paragraphs": [[{{"who": "narrator", "feel": "tense", "hi": "...", "roman": "..."}}, ...], ...]}}
A paragraph is a list of one to four lines. "who" is "narrator" or a name from the people, exactly as written there.
"feel" is one of {feels}. "hi" is the line in Devanagari, "roman" the same words in Roman Hinglish, word for word, the
way Indians type Hindi on a phone ("Maalik ne hisaab dekha."): the same number of words in the same order, the same
punctuation. No quotation marks: the voice changes when somebody else speaks."""

RULES = """- Simple everyday Hindi (Hindustani), the words people speak at home; no heavy Sanskrit, no English sentences.
- Short sentences, most under nine words. End each with ".", "?" or "!" (never "।"). Numbers in words.
- At least a third of the lines are spoken by the people themselves, the way real people talk: they interrupt, avoid
  the question, say less than they know. Each person speaks only for themselves, never tells the story.
- The narrator says what can be seen and heard, never what it means. No "usse dukh hua": show the hand that stops.
- Never explain a clue before the last chapter, and never tell the viewer that something is a secret or a mystery.
- Every line is new: an event, a detail, a decision. Nothing twice, no summing up, no preaching, no "dosto"."""

CHAPTER = """You are writing chapter {i} of {n} of the Hindi story "{title}" for the channel Kahaniverse.
All chapters: {plan}
This chapter: {chapter}. {brief}
People: {cast}
The clue the viewer reads wrongly: {clue}
The story before this chapter ended with: {prev}

Write about {words} spoken Hindi words. One narrator tells it; the people speak their own lines.
{rules}
{extra}
{lines}"""

EDITOR = """You are the editor of the channel Kahaniverse, with your thumb over the screen, ready to swipe away. Below is
chapter {i} of {n} of the Hindi story "{title}" ({have} words, wanted about {words}).
{problems}
Find every line that is dull, expected, explained, or told too early, and every place where a viewer would leave.
Then write the chapter again so that nobody leaves: cut or replace those lines, start later, give the best line to a
person instead of the narrator, make the last line leave something open{end}. Keep the people, the events and the clue.
{rules}
{lines}

CHAPTER
{text}"""

ROMAN = """Write each Hindi paragraph below in Roman Hinglish, word for word, the way Indians type Hindi on a phone.
Exactly the same number of words as the Hindi, in the same order, with the same punctuation.
Return JSON: {{"roman": ["...", "..."]}} with exactly {n} items.

{pars}"""

SHOTS = """You draw the storyboard of the Hindi story "{title}": one picture for each numbered beat below (Roman Hinglish).
People:
{cast}
Places: {places}
For each beat return {{"who": ["names"], "shot": "...", "scene": "..."}}:
- "scene": in English, exactly what happens in this beat: the action, the face, the place, the time of day, the light.
  Name the people by their names only, never describe their clothes or face features here. No writing in the picture.
- "who": only the people seen in it, by name. One person in most pictures, never more than two. Nobody for an object.
  When a person speaks the beat, show that person speaking.
- "shot": one of {frames}. Never the same shot twice in a row; about one in five is hands or object.
Every picture is tall, for a phone held upright (9:16): one clear subject in the middle, standing or seen from the waist
up; people side by side stand close together. Nothing that matters at the very top or in the lowest third, where the
words are. Show only what the beat says, not what came before or comes later.
Return JSON: {{"shots": [...]}} with exactly {n} items.

{beats}"""

HOOK = ("This opening decides whether a viewer stays. The first line has at most eight words and shows the strangest "
        "moment of the story ({question}) as if it were nothing special. No names explained, no \"ek gaon mein\", no "
        "weather. The second line makes it stranger. Only then go back to where it began, in one line.")
MIDDLE = "Raise the price: what was a worry in the last chapter is a danger now. End so that the next chapter is needed."
LAST = ("First let the viewer believe the wrong answer for a moment. Then show the clue again and let a person, not the "
        "narrator, give the answer ({twist}). End on one quiet line that carries the lesson ({moral}) without saying it.")

DEVANAGARI = re.compile(r"[\u0900-\u097f]")
VOWELS = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
          "ऋ": "ri"}
SIGNS = {"ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ृ": "ri",
         "ं": "n", "ँ": "n", "ः": "h"}
LETTERS = dict(zip("क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह".split(),
                   "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h".split()))
NUKTA = {"क": "q", "ख": "kh", "ग": "gh", "ज": "z", "ड": "r", "ढ": "rh", "फ": "f"}


def romanize(word):
    """A last resort when the model's Roman line does not match the Hindi one: a plain letter by letter Hinglish,
    with the short "a" left off at the end of a word the way it is spoken."""
    out, i = "", 0
    while i < len(word):
        ch, nxt = word[i], word[i + 1:i + 2]
        if ch in LETTERS:
            sound = LETTERS[ch]
            if nxt == "\u093c":  # nukta: क़ ज़ फ़ ड़
                sound, i = NUKTA.get(ch, sound), i + 1
                nxt = word[i + 1:i + 2]
            out += sound
            if nxt == "्":
                i += 1
            elif nxt not in SIGNS and DEVANAGARI.match(nxt or "x"):
                out += "a"
        elif ch in VOWELS:
            out += VOWELS[ch]
        elif ch in SIGNS:
            out += SIGNS[ch]
        elif ch not in "्\u093c":
            out += ch
        i += 1
    return re.sub(r"aa(?=[^a-z]*$)", "a", re.sub(r"ee(?=[^a-z]*$)", "i", out))


def study(title, genre):
    """The titles of this kind that people really click, from YouTube's own search. A story is made up, its viewers are
    not. Without an answer (YouTube turns some machines away) the story is written without it."""
    try:
        import meta
        found = meta.look_up([f"{genre.replace('-', ' ')} hindi kahani", "emotional hindi kahani", title])
    except Exception as err:
        writer.say(f"no titles from YouTube ({str(err)[:80]}), the story is written without them")
        return ""
    top = "\n".join(f"{v['views']:>11,} views | {v['title']}" for v in found[:20])
    return ("What viewers of such stories click on. Learn what makes them curious, copy no plot and no title:\n" + top) if top else ""


NOT_HIS, NOT_HERS = r"\b(saree|sari|dupatta|lehenga|blouse|bangles|salwar|nose ring|bindi)\b", \
    r"\b(beard|moustache|mustache|turban|dhoti|sherwani|kufi)\b"


def people(cast):
    """The people by name, each with a sex, an age, one look and a voice. Clothes of the other sex are replaced."""
    out = {}
    for c in cast:
        sex = c.get("sex") if c.get("sex") in ("man", "woman", "boy", "girl") else "man"
        male = sex in ("man", "boy")
        clothes, look = c.get("clothes") or "", c.get("look") or ""
        if not clothes or re.search(NOT_HIS if male else NOT_HERS, clothes, re.I):
            clothes = "a cream kurta pyjama" if male else "a maroon salwar kameez with a dupatta"
        if not male:
            look = ", ".join(x for x in look.split(",") if not re.search(NOT_HERS, x, re.I)).strip()
        age = c.get("age") if isinstance(c.get("age"), int) else 40
        out[c["name"]] = {"sex": sex, "age": age, "voice": c.get("voice") or "",
                          "look": f"a {age} year old Indian {sex}, {look}, wearing {clothes}".replace(", ,", ",")}
    return out


def matched(pars, names=()):
    """The chapter's paragraphs as lists of lines {who, feel, hi, roman} with the same words in both; a Roman line that
    came back with a different word count is asked for once more, then made letter by letter."""
    clean = lambda x: re.sub(r"[\"“”«»]", "", str(x or "")).replace("।", ".").strip()
    out = []
    for par in pars:
        lines = [{"who": x.get("who") if x.get("who") in names else "narrator",
                  "feel": x.get("feel") if x.get("feel") in FEELS else "calm",
                  "hi": clean(x.get("hi")), "roman": clean(x.get("roman"))}
                 for x in (par if isinstance(par, list) else [par]) if isinstance(x, dict) and clean(x.get("hi"))]
        out += [lines] if lines else []
    flat = [x for par in out for x in par]
    wrong = lambda x: len(x["hi"].split()) != len(x["roman"].split()) or DEVANAGARI.search(x["roman"])
    bad = [x for x in flat if wrong(x)]
    if bad:
        got = writer.llm(ROMAN.format(n=len(bad), pars="\n\n".join(x["hi"] for x in bad)), as_json=True, temp=0.2)
        for x, r in zip(bad, got.get("roman", [])):
            x["roman"] = clean(r)
    for x in flat:
        if wrong(x):
            made = " ".join(romanize(w) for w in x["hi"].split())
            x["roman"] = re.sub(r"(^|[.?!] )([a-z])", lambda m: m.group(1) + m.group(2).upper(), made)
    return out


def roman(par):
    return " ".join(" ".join(x["roman"].split()) for x in par)


def plain(pars):
    return "\n\n".join(roman(p) for p in pars)


def count(pars):
    return sum(len(x["hi"].split()) for p in pars for x in p)


def as_text(pars):
    return "\n\n".join("\n".join(f"{x['who']} ({x['feel']}): {x['hi']}" for x in p) for p in pars)


def teller(said, a, b):
    """Who says most of the words a to b of a paragraph. said: its lines [[who, feeling, number of words]]."""
    names = [who for who, _, n in said for _ in range(n)][a:b]
    return max(dict.fromkeys(names), key=names.count, default="narrator")


def picture(shot, cast, fallback, says="narrator"):
    """One picture line of script.md: "[Karim] close up of the face: Karim counts the coins". The names stand in front;
    visuals.compose puts the look of each in their place. A person seen alone while they say the line is drawn speaking."""
    shot = shot if isinstance(shot, dict) else {"scene": str(shot or "")}
    who = [n for n in shot.get("who") or [] if n in cast][:2]
    frame = FRAMES.get(shot.get("shot"), FRAMES["medium"])
    if who == [says] and frame in (FRAMES["close"], FRAMES["medium"]):
        frame += ", speaking"
    return f"[{'+'.join(who)}] {frame}: {' '.join((shot.get('scene') or fallback).split())}"


def script(title, minutes, folder, premise="", genre=""):
    """script.md (Roman Hinglish) and the story's files in parts/ for one story."""
    parts = folder / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    keep = lambda f, data: f.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    read = lambda f: json.loads(f.read_text(encoding="utf-8"))
    n = max(4, min(6, round(minutes / 2.5))) if minutes > 3 else 2
    f = parts / "outline.json"
    if not f.exists():
        kind = GENRES.get(genre, genre or "any of: " + "; ".join(GENRES.values()))
        writer.say("six ideas, then the plan")
        ideas = writer.llm(PITCH.format(title=title, premise=premise or title, genre=kind, study=study(title, genre)),
                           as_json=True, temp=1.0, role="write").get("ideas", [])
        keep(f, writer.llm(OUTLINE.format(minutes=minutes, title=title, n=n, genre=kind,
                                          ideas=json.dumps(ideas, ensure_ascii=False)), as_json=True, temp=0.8, role="write"))
    plan = read(f)
    cast = people(plan.get("cast", []))
    keep(parts / "cast.json", cast)
    if plan.get("thumb_picture"):
        who = plan.get("thumb_who") if plan.get("thumb_who") in cast else ""
        (folder / "research").mkdir(exist_ok=True)
        keep(folder / "research" / "thumbnail.json", {"design": "story", "name": plan["thumb"],
                                                      "picture": f"[{who}] {plan['thumb_picture']}"})
    chapters = plan["chapters"]
    words = minutes * SPOKEN // len(chapters)
    shown = "\n".join(f"- {name}: {c['look']}" for name, c in cast.items())
    places = "; ".join(f"{p['name']}: {p['look']}" for p in plan.get("places", []))
    summary = " | ".join(f"{i}. {c['title']}" for i, c in enumerate(chapters, 1))
    form = {"rules": RULES, "lines": LINES.format(feels=", ".join(FEELS))}
    prev, said, hindi, spoken = "(this is the opening)", "", {}, {}
    md = [f"# {title}", f"thumb: {plan['thumb']}", f"hook: {plan['hook']}", ""]
    for i, c in enumerate(chapters, 1):
        f = parts / f"ch{i:02d}.json"
        if not f.exists():
            writer.say(f"writing chapter {i} of {len(chapters)}")
            extra = (HOOK.format(question=plan.get("question", "")) if i == 1 else
                     LAST.format(twist=plan.get("twist", ""), moral=plan.get("moral", "")) if i == len(chapters) else MIDDLE)
            ask = lambda prompt: matched(writer.llm(prompt, as_json=True, temp=0.9, role="write").get("paragraphs", []), cast)
            pars = ask(CHAPTER.format(i=i, n=len(chapters), title=title, plan=summary, chapter=c["title"], extra=extra,
                                      brief=c.get("brief", ""), cast=shown, clue=plan.get("clue", ""), prev=prev,
                                      words=words, **form))
            problems = repeats(plain(pars), said)
            writer.say(f"chapter {i}: the editor reads it")
            better = ask(EDITOR.format(i=i, n=len(chapters), title=title, have=count(pars), words=words, text=as_text(pars),
                                       problems=f"It says these twice: {'; '.join(problems[:8])}." if problems else "",
                                       end="" if i < len(chapters) else ", but the question of the video is answered",
                                       **form))
            if 0.7 * words <= count(better) and len(repeats(plain(better), said)) <= len(problems):
                pars = better
            keep(f, pars)
        pars = read(f)
        said += "\n" + plain(pars)
        prev = as_text(pars)[-700:]

        groups = [[b for par in writer.beats(roman(p), WORDS) for b in par] for p in pars]
        hindi.update((roman(p), " ".join(x["hi"] for x in p)) for p in pars)
        spoken.update((roman(p), [[x["who"], x["feel"], len(x["hi"].split())] for x in p]) for p in pars)
        beats, says = [b for g in groups for b in g], []
        for p, g in zip(pars, groups):
            at = 0
            for b in g:
                says.append(teller(spoken[roman(p)], at, at + len(b.split())))
                at += len(b.split())
        f = parts / f"shots{i:02d}.json"
        if not f.exists():
            writer.say(f"picture list for chapter {i} of {len(chapters)}")
            got = writer.llm(SHOTS.format(title=title, cast=shown, places=places, n=len(beats), frames=", ".join(FRAMES),
                                          beats="\n".join(f"{k}. {b}" for k, b in enumerate(beats, 1))),
                             as_json=True, temp=0.6, fast=True).get("shots", [])
            keep(f, [picture(got[k] if k < len(got) else {}, cast, b, says[k]) for k, b in enumerate(beats)])
        md += [f"## {c['title']}", f"card: {c.get('card') or c['title']}", f"visuals: {c['title']}", ""]
        pics = iter(read(f))
        for g in groups:  # a paragraph of the story stays one paragraph: the voice pauses between them, not between beats
            md += [line for beat in g for line in (f"> {next(pics)}", beat)] + [""]
    keep(parts / "hindi.json", hindi)
    keep(parts / "lines.json", spoken)
    (folder / "script.md").write_text("\n".join(md), encoding="utf-8")
    total = sum(len(s.split()) for s in hindi.values())
    talk = sum(k for x in spoken.values() for who, _, k in x if who != "narrator")
    print(f"  script: {total} words, about {total / SPOKEN:.1f} minutes, {len(chapters)} chapters, "
          f"{talk * 100 // max(total, 1)}% spoken by the people", flush=True)
    return folder / "script.md"
