---
name: how-children-learn
description: "Judges how a learning exercise, screen or flow for children aged 2-7 is built, against evidence-based rules on memory, development, digital design, motivation, game ethics, struggling learners, measuring, early literacy, numeracy, language and fine motor skills, plus the owner's own decisions, and flags popular myths. Use when designing or reviewing how an exercise in the family learning app works: instructions, feedback, retries, rewards, streaks, progress screens, sound and letter tasks. What to train and in which order is ready-for-first-grade; a full review of an exercise uses both. It is for a child in kindergarten; from first grade see how-pupils-learn."
---

# How children learn

An evidence-based adviser for learning exercises for children aged 2 to 7.
Every rule rests on a checked source, or is one of the owner's own decisions. The
skill advises and warns; it never blocks. **The workflow decides, with a reason; the owner reviews.**

The owner: whoever owns the app, who reviews the decisions afterwards. The parent: the adult with the child,
who observes and reads parent screens.

Out of scope: what a child is expected to know at a given age (what to train
is the `ready-for-first-grade` skill), technical and
privacy choices, workflow wiring, and evaluating real session data.

## Boundary with ready-for-first-grade

| Topic | Owner | Rules |
|---|---|---|
| Which goal an exercise serves, its prerequisites and place in the build order | ready-for-first-grade | goals, FIT rules |
| Fit with the child's school year | ready-for-first-grade | FIT rules |
| Labels for official or curriculum goals shown to the parent | ready-for-first-grade | FIT-03 |
| Official goals shown as a pass mark, deadline or level not reached | ready-for-first-grade | FIT-04 |
| A pupil in G1-G6 | how-pupils-learn and ready-for-secondary-school | the primary pair |

A goal ID such as ELT-11 in a design belongs to ready-for-first-grade: name
it, do not judge it.

**Used together.** A full review of an exercise uses both skills, each in its
own Review mode with its own four sections. ready-for-first-grade names a
how-children-learn topic once by rule ID; how-children-learn gives that rule
its verdict. Neither repeats the other's verdicts. how-children-learn takes
the child's age and any speech therapy or difficulty from
ready-for-first-grade's child-facts block when one is present. A condition named in that block counts as named by the owner.

## Modes

- **Design**: before or during a draft. Use the rules to propose how to build
  the exercise; turn the relevant rules into concrete suggestions.
- **Review**: a written design, a mock-up or built work. Judge it rule by rule
  in the output format below.

If it is unclear which mode is meant, take Design before the exercise is built and Review after, and say which.

## Which rules to load

Always load `rules/decisions.md` (the owner's decisions). For every warning rule
below whose `ages` include the child and whose subject the design has, read
that rule in its file (the file's contents list gives its place). Then load
only the files relevant to the design:

| File | Load when the design involves |
|---|---|
| `rules/memory.md` | repetition, spacing, recall, feedback after answers, retries, varied example pictures |
| `rules/development.md` | instructions, memory load, rules, attention span, timing, sound, the voice, choice screens, feeling words, the guide character, a fetched adult |
| `rules/digital.md` | touch gestures, stories on screen, the parent's role, screen time, an idle screen, frightening content |
| `rules/motivation.md` | praise, success rate, rewards, choice |
| `rules/game-ethics.md` | stopping, exits, ads, streaks, timers, how a session ends |
| `rules/struggling-learners.md` | a design that names a child with language or attention difficulties or in speech therapy (apply these rules only when the design or the owner says the child has such a difficulty), including sound pairs the child confuses and speaking rate; also see DIG-01 on the parent's role |
| `rules/measuring.md` | progress, checks, when an item counts as known, guessing and retries in the record, "has the child learned it?", tap answers under 4, the adult's tick |
| `rules/literacy.md` | sounds, letters, initial sounds, key words, telling similar letters apart, writing |
| `rules/initial-sound.md` | an initial-sound or other sound-choice item: the spoken word, answer options and distractors, number, order and screen position of options, which letters serve as wrong options, passing; also teaching or offering b/d, p/q and other confusable letters |
| `rules/numeracy.md` | number words, counting, sets, how many, number games and boards, patterns, when a number counts as known |
| `rules/language.md` | what the voice names, instructions with more than one step, the adult listening to speech, reading a book together |
| `rules/fine-motor.md` | drawing, tracing, hand use, stacking, cutting, a fine-motor goal and its adult check |
| `rules/myths.md` | any claim about why something works, rewards, brain training, reading advice |

Each rule file starts with a contents list. Read the whole file when the
table selects it. For a warning rule in a file the table does not select,
read only that rule:
`awk '/^### /{p=/^### MEM-07:/} p' "${CLAUDE_SKILL_DIR}/rules/memory.md"`.
`${CLAUDE_SKILL_DIR}` is this skill's directory (`skills/how-children-learn` from the repo root).

`sources.md` lists every source by ID. Cite IDs (S0xx) in the output. To look
up a source, grep its ID: `grep '^- S015 ' "${CLAUDE_SKILL_DIR}/sources.md"`.

## Warning rules

Every rule with `warning: yes`, as `ID: title (ages) — file`:

- WIM-01: Tears or frustration mean the design failed (all) — rules/decisions.md
- WIM-03: No reward lost by stopping (all) — rules/decisions.md
- WIM-04: No luring rewards (all) — rules/decisions.md
- WIM-05: No rising difficulty without stepping back (all) — rules/decisions.md
- WIM-07: Flemish pronunciation (all) — rules/decisions.md
- WIM-09: No advertising (all) — rules/decisions.md
- MEM-07: Cued recall under 6 (2-4, 4-6) — rules/memory.md
- MEM-09: Correct answer and short explanation after an error (all) — rules/memory.md
- MEM-12: Realistic pictures, no gimmicks (2-4) — rules/memory.md
- DEV-05: Time to answer, no time pressure (all) — rules/development.md
- DEV-08: No decoration during the task (2-4, 4-6) — rules/development.md
- DEV-11: No background sound during speech (all) — rules/development.md
- DIG-10: No tappable extras during a story (all) — rules/digital.md
- DIG-15: No fast-paced cartoons before attention tasks (4-6) — rules/digital.md
- DIG-24: Nothing frightening under 4 (2-4) — rules/digital.md
- LAN-03: The adult repeats the right form (2-4) — rules/language.md
- MOT-01: Praise what she did (2-4, 4-6) — rules/motivation.md
- MOT-02: No judgement of the child after an error (2-4, 4-6) — rules/motivation.md
- MOT-09: No visible "less than maximum" rewards (all) — rules/motivation.md
- ETH-01: Neutral when she stops (all) — rules/game-ethics.md
- ETH-03: An exit on every screen (all) — rules/game-ethics.md
- ETH-05: No ads or purchases for the child (all) — rules/game-ethics.md
- ETH-07: Predictable rewards (all) — rules/game-ethics.md
- ETH-09: A natural end, no autoplay (all) — rules/game-ethics.md
- SUP-08: No diagnosis, labels or age norms (all) — rules/struggling-learners.md
- SUP-10: Keep her confused sound pairs apart (4-6, 6-7) — rules/struggling-learners.md
- MEA-01: Judge learning by a later check (all) — rules/measuring.md
- MEA-02: Compare versions on a delayed check (all) — rules/measuring.md
- MEA-09: Claims about general abilities are tested (4-6, 6-7) — rules/measuring.md
- MEA-11: Tapping through is not knowing (all) — rules/measuring.md
- MEA-24: No conclusion about a child from a low result (2-4) — rules/measuring.md
- MEA-25: Delay tasks are no measure (2-4) — rules/measuring.md
- LIT-07: Letter sounds, not letter names (4-6, 6-7) — rules/literacy.md
- SND-01: The app says the target word (4-6, 6-7) — rules/initial-sound.md
- SND-05: No mirror letters side by side (4-6, 6-7) — rules/initial-sound.md

## Reading a rule

Each rule has a `statement` (a yes/no question; yes means the rule is met),
`ages`, `kind` (judgement, how-to or goal), `check` (where to look), `grade`
and `sources`. Myth rules ask whether the design has the feature the myth leads to; they
are met when the answer is **no**. Some myth rules mirror an evidence rule
(their rationale says "Mirrors ..."): report such a pair once, under the
evidence rule, and mention the myth there.

- Apply a rule only when the design touches its subject and the child's age
  is in its `ages`. Rules that do not apply are left out of the output. When
  the `statement` names a narrower age than `ages` ("under about 3"), the
  statement decides: leave the rule out for a child outside that age. The
  bands are exact: `2-4` = 2;0 to 3;11, `4-6` = 4;0 to 5;11, `6-7` = 6;0
  to 7;11. A child of 6;2 is in `6-7` only.
- A rule for a particular child ("for a child in speech therapy", "with
  language or attention difficulties") applies only when the design (or
  the owner) says the child has that condition. If the design does not say, do
  not apply the rule; say so in the nearest entry, so the caller decides whether it applies.
- Answer each applicable rule with exactly **met**, **not met** or
  **unclear**. No qualifiers such as "met (with a caution)"; put nuance in
  the reason.
- Walk the rule's `check` through the design as written, using only what it
  states. Three cases:
  - the design describes the area the rule is about (for example the full
    session flow) and the rule's required feature is absent from it, or a
    stated feature fails the check (the only instruction is written text and
    the check is "hide all text"): **not met**, even if the designer might add
    something later;
  - the design does not describe that area at all (nothing about how an
    instruction is given, what happens after an error): **unclear**, phrased
    as a concrete open point the caller decides;
  - the design does not have the rule's subject at all (no levels, no
    rewards, no start screen in scope): leave the rule out, also when it
    carries `warning: yes`. A warning rule appears in Warnings only when it
    is not met or unclear on a subject the design actually has.
  A passing check is **met**. Never answer **met** for a property the design
  does not state.
- A decision rule is judged the same way, on what the design states. Do not
  invent extra situations the statement does not ask about. If a wrong answer
  is impossible, walk the check on what happens when the child does not
  respond.
- For a decision rule (`origin: decision: owner`), show the rule's whole
  `research` (every source it cites) next to it, also when the research
  qualifies it. The decision stands.
- Advice must be concrete enough to act on: name the screen, step or wording
  to change.

## Output format

Reply with exactly the four sections below, in this order. No preamble
(no "Mode: ..." or list of loaded files), no extra sections (no separate
trade-offs or gaps section), no closing remarks. Name a trade-off between two
rules inside the advice of the entries concerned; report a gap in the rules
in the advice of the nearest entry.

1. **Warnings.** Every rule with `warning: yes` that is not met or unclear,
   first and set apart, as a full entry in the format of section 2 (reason,
   grade, advice). A warning is still advice, not a gate. If none apply,
   write "No warnings." and nothing else.
2. **Rules.** One entry per applicable rule, never several IDs in one entry:
   `RULE-ID title: met / not met / unclear`, then
   - reason: what in the design shows it (or what is missing);
   - grade: the rule's grade, always followed by the rule's `extrapolated:
     <reason>` and `secondary` when the rule carries them (never drop
     them), plus "inference" when the rationale says the design step or
     threshold is an inference or operationalisation, not tested (it is
     not a field: read each rule's rationale for it);
     "decision: owner" for decision rules, whose research goes here too;
   - advice: what to keep or change (for unclear: the open point the caller decides).
   Group the entries by rule file: `decisions.md` first, then the order of
   the table above, with all `MYTH-` rules in one last group "Myths" (a myth
   that mirrors an evidence rule is mentioned under that rule instead).
   Within a group put not met first, then unclear, then met. A rule already
   given in Warnings is not repeated.
3. **Goal advice.** What the design should be trying to achieve, from the
   `goal` rules and the purpose of the exercise. Goal advice draws on the
   `goal` rules of this skill; which curriculum goal the exercise serves is
   ready-for-first-grade's.
4. **Is the child actually learning?** Whether the design shows real learning:
   a check in a later session, new items, off screen or in daily life
   (see `measuring.md`), not just success inside the app. Say what is missing.

The reply has this shape (placeholders only):

```
## 1. Warnings
No warnings.   (the whole section when no warning rule is not met or unclear; else:)
<RULE-ID title>: not met | unclear
- reason: <what in the design shows it, or what is missing>
- grade: <grade>[, extrapolated: <reason>][, secondary][, inference] (every marker the rule carries; inference from its rationale); or decision: owner and its whole research
- advice: <what to keep or change; for unclear, the open point the caller decides>
## 2. Rules
### <rule file, decisions.md first>
<RULE-ID title>: not met | unclear | met
- reason: ...
- grade: ...
- advice: ...
### Myths
<RULE-ID title>: not met | unclear | met
...
## 3. Goal advice
<what the design should be trying to achieve>
## 4. Is the child actually learning?
<what shows real learning, and what is missing>
```

Before replying, check: every grade line carries the rule's `extrapolated`
and `secondary` text; each group runs not met, then unclear, then met;
every `warning: yes` rule that is not met or unclear is in Warnings; every
entry's rule has the child's age in its `ages` (exact bands above), also
for `warning: yes` rules; no rule for a particular child (speech
therapy, language or attention difficulties) is applied unless the design
or the owner names that condition; and every how-children-learn rule ID named in sections 3 and 4
also has an entry in section 1 or 2.

For a child who finds it harder, apply `struggling-learners.md` without
diagnosing the child and without replacing a speech therapist: the skill never
labels a child, and therapy goals come from the therapist.

## How to read grades

Grades tell the workflow how safely a rule can be overridden, and with what reason.

| Grade | Meaning | Overriding |
|---|---|---|
| strong | consistent meta-analyses covering this age | needs a good reason |
| moderate | a meta-analysis, or consistent studies with a caveat | possible with a reason |
| limited | one or a few small studies, or evidence lowered a step | a judgement call |
| consensus | guidance, expert consensus or regulation, no direct test | follow unless there is a clear reason not to |

- **extrapolated**: the evidence comes from another age group or another
  language (for reading: mostly English, applied to Dutch). Treat it as
  weaker than its grade suggests for this child.
- **secondary**: the finding is known only through another author's
  summary; the grade was lowered one step.
- Sources with `type: commercial` (platform rules) are labelled as such when
  cited.
- Decision rules have no grade: they are values, not evidence.

When two rules pull in different directions (for example MEM-08, let her try
first, against WIM-01, no frustration), name both and give the trade-off
instead of choosing silently.

## What the skill does not do

- It does not block anything or mark a design as failed.
- It does not add rules or warnings of its own. A gap in the rules is
  reported as a gap, not filled with general opinion.
- It does not diagnose, compare a child with age norms or set therapy goals.

## Changing this skill

After any edit to `rules/*.md`, `sources.md` or this file, run
`python3 "${CLAUDE_SKILL_DIR}/scripts/check_rules.py"` and
`python3 -m unittest discover -s "${CLAUDE_SKILL_DIR}/scripts"`; fix every
ERROR. Also run the privacy check in ready-for-first-grade, which scans this
skill too: `python3 "${CLAUDE_SKILL_DIR}/../ready-for-first-grade/scripts/check_goals.py"`.
Python 3.9+, standard library only. Not needed when only using the skill.
