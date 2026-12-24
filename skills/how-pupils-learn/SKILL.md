---
name: how-pupils-learn
description: "Judges how a learning exercise, screen or flow for pupils aged 6-12 (first to sixth grade of Flemish primary school) is built, against evidence-based rules on memory, development, digital design and written instructions, motivation, game ethics, struggling learners, measuring, reading, writing, language, maths and the other learning areas, plus the owner's own decisions, and flags popular myths. Use when designing or reviewing how an exercise for a pupil in G1-G6 works in the family learning app: instructions, feedback, retries, rewards, streaks, progress screens, reading and spelling tasks. What to train and in which order is ready-for-secondary-school; a full review of an exercise uses both; for a child in kindergarten see how-children-learn."
---

# How pupils learn

An evidence-based adviser on how a learning exercise for a pupil in Flemish primary
school (G1 to G6, ages 6 to 12) is built. Every rule rests on a checked source, or is one
of the owner's own decisions. The skill advises and warns; it never blocks. **The workflow
decides, with a reason; the owner reviews.**

The owner: whoever owns the app, who reviews the decisions afterwards. The parent: the adult
with the pupil, who observes and reads parent screens.

Out of scope: what a pupil is expected to learn in a school year (what to train is the
`ready-for-secondary-school` skill), technical and privacy choices, workflow wiring, and
evaluating real session data.

## First: is the child in primary school?

The school year decides, never the age. A child in K0-K3 gets `how-children-learn` and
`ready-for-first-grade`, also at 6 or 7; for such a child reply only: "This child is in
kindergarten (<school year>): judge the design with how-children-learn and
ready-for-first-grade, not with how-pupils-learn." A pupil in G1-G6 gets this skill and
`ready-for-secondary-school`. When the school year is not given, say that it decides and
that this answer assumes G1-G6, in the first entry.

## Boundary with ready-for-secondary-school

| Topic | Owner | Rules |
|---|---|---|
| Which goal an exercise serves, its prerequisites and place in the build order | ready-for-secondary-school | goals, FIT rules |
| Fit with the pupil's school year | ready-for-secondary-school | FIT rules |
| Labels for official or curriculum goals shown to the parent | ready-for-secondary-school | FIT-03 |
| Official goals or school years shown as a pass mark, deadline or level not reached | ready-for-secondary-school | FIT-04 |
| A kindergarten goal still on offer in G1 | ready-for-secondary-school | FIT-05 |
| An imitated end-of-primary or network test, a certificate pass mark, or a forecast of a test result, the certificate or a secondary-school stream | ready-for-secondary-school | FIT-07 |

A goal ID such as RDG-05 in a design belongs to ready-for-secondary-school: name it, do
not judge it. Goals the child facts mark as known are facts about the pupil, named, never
judged: a known goal meets a rule's condition on an earlier, prerequisite skill (MAT-01,
REA-01); it never makes the design's own concept, procedure or items familiar to her
(DEV-05, DEV-14, MEM-13, MEM-21; see Reading a rule).

**Used together.** A full review of an exercise uses both skills, each in its own Review
mode with its own four sections. ready-for-secondary-school names a how-pupils-learn
topic once, by rule ID or boundary-table topic; how-pupils-learn gives that rule its verdict. Neither repeats the
other's verdicts. how-pupils-learn takes the pupil's age, school year and any speech
therapy or difficulty from ready-for-secondary-school's child-facts block when one is
present. A condition named in that block counts as named by the owner.

**With the kindergarten skill.** Rule IDs live in their own skill: `MEM-nn` here and
`MEM-nn` in `how-children-learn` are different rules. A rule that has a kindergarten
counterpart names it skill-qualified (`how-children-learn:MEM-nn`). The owner's decisions keep
their number in both skills.

## Modes

- **Design**: before or during a draft. Use the rules to propose how to build the
  exercise; turn the relevant rules into concrete suggestions.
- **Review**: a written design, a mock-up or built work. Judge it rule by rule in the
  output format below.

If it is unclear which mode is meant, take Design before the exercise is built and Review
after, and say which.

## Which rules to load

Always load `rules/decisions.md` (the owner's decisions). For every warning rule below whose
`ages` include the pupil, or that applies to her as a lead (see "Reading a rule"), and
whose subject the design has, read that rule in its file (the file's contents list gives
its place); a warning rule of `struggling-learners.md` or `struggling-learners-areas.md`
only under that file's condition or a subject the table gives it for every pupil. Then load only the files relevant to the
design:

| File | Load when the design involves |
|---|---|
| `rules/memory.md` | repetition, spacing, retrieval, feedback after answers, automatising facts, who plans the practice |
| `rules/memory-examples.md` | worked examples, comparing solutions or strategies, variation, mixing confusable categories or task types |
| `rules/development.md` | instructions, working memory load, attention, timing, reasoning, explaining or checking one's own work |
| `rules/digital.md` | written or spoken instructions, text-to-speech, reading on screen, plain task text, typing |
| `rules/digital-screen.md` | touch, stories on screen, screen time and breaks, calm media, self-paced practice, speech recognition, the parent's role |
| `rules/motivation.md` | praise, feedback wording, success rate, rewards, choice, mindset messages |
| `rules/game-ethics.md` | stopping, exits, ads, streaks, timers, leaderboards, competition, how a session ends |
| `rules/struggling-learners.md` | a design that names a pupil with reading, spelling, maths, language or attention difficulties (apply these rules only when the design or the owner says the pupil has such a difficulty), extra practice, support without a diagnosis, aids, the dose of extra practice; SUP-01, SUP-05 and SUP-06 (no label or norm, difficulties only in the parent's view, comparison only with herself) apply to every design with a progress screen or a parent view, and SUP-32 (from 8: practice called a test, or a mark or score that counts towards something), SUP-33 (from 10: an exercise presented as preparation for the network test or the Flemish tests, or a statement, mark, level or percentage about those tests, the certificate of primary education or a secondary stream) and SUP-38 (from 10: a G5 or G6 placement, an end-of-G6 minimum goal or a population goal shown to her or the parent; a French level is LAN-27's) to every design with that subject |
| `rules/struggling-learners-areas.md` | with `struggling-learners.md`, when the named difficulty is in reading, spelling, maths or language, or the pupil is in speech therapy (SUP-10): word choice, speed practice, timed facts, models, fractions, reading support |
| `rules/measuring.md` | progress, checks, when an item counts as known or automatised, the right answer after a wrong one, fluency and reading speed, guessing on multiple choice |
| `rules/measuring-adult.md` | the adult's judgement of reading aloud, a retelling or speaking, and an adult's "gelukt" set against the app's check |
| `rules/reading.md` | decoding, graphemes, reading words and sentences, word-reading fluency drills |
| `rules/reading-texts.md` | reading texts aloud to an adult, rereading, fluency in text, free reading, choosing texts, reading comprehension |
| `rules/writing.md` | spelling, dictation, handwriting, writing words and texts |
| `rules/writing-verbs.md` | verb spelling: verb forms, homophone endings, the steps of a verb rule, verb items and their record |
| `rules/language.md` | listening, speaking, conversation, presenting, vocabulary in Dutch |
| `rules/language-french.md` | French: listening, reading, speaking, words, spelling and checks |
| `rules/maths.md` | number, operations, number facts, mental arithmetic, fractions and decimals, ratio and proportion, word problems, money |
| `rules/maths-measure.md` | clock and durations, measuring and conversions, area and volume, angles, maps and scale, spatial tasks, geometry, graphs, the mean, chance |
| `rules/other-areas.md` | world orientation, history, maps and concepts, science and fair tests, arts and music, interpreting art, physical activity, swimming and traffic |
| `rules/other-areas-digital.md` | digital media, online safety, personal data, advertising, coding and algorithms, searching and judging sources, AI |
| `rules/other-areas-learning.md` | learning to learn (plan, check, look back, predicting her own result, strategies, mind maps, planning next time), social and emotional learning, feelings, bullying, conflicts, behaviour goals |
| `rules/myths.md` | any claim about why something works, learning styles, brain training, reading advice |

Each rule file starts with a contents list. Read the whole file when the table selects
it. For a warning rule in a file the table does not select, read only that rule:
`awk '/^### /{p=/^### MEM-nn:/} p' "${CLAUDE_SKILL_DIR}/rules/memory.md"`, with the rule's ID in place of `MEM-nn`.
`${CLAUDE_SKILL_DIR}` is this skill's directory (`skills/how-pupils-learn` from
the repo root).

`sources.md` lists every source by ID. Cite IDs (`Snnn`, S001 to S713) in the output. To look up a
source, grep its ID: `grep '^- S015 ' "${CLAUDE_SKILL_DIR}/sources.md"`. Both child
skills number their sources from `S001`, so a source of `how-children-learn` is cited with
its skill (`how-children-learn S015`).

## Warning rules

Every rule with `warning: yes`, as `ID: title (ages) — file`:

- WIM-01: Tears or frustration mean the design failed (all) — rules/decisions.md
- WIM-03: No reward lost by stopping (all) — rules/decisions.md
- WIM-04: No luring rewards (all) — rules/decisions.md
- WIM-05: No rising difficulty without stepping back (all) — rules/decisions.md
- WIM-07: Flemish pronunciation (all) — rules/decisions.md
- WIM-09: No advertising (all) — rules/decisions.md
- DEV-02: Keep it visible or say it again (6-8, 8-10, 10-12) — rules/development.md
- DEV-08: Time to answer, no time pressure (6-8, 8-10, 10-12) — rules/development.md
- DEV-14: Guided discovery, not discovery alone (6-8, 8-10, 10-12) — rules/development.md
- SCR-02: The instruction plays by itself (6-8) — rules/digital.md
- SCR-06: Steps named in the order they are done (6-8) — rules/digital.md
- SCR-14: Reading on screen at her own pace (6-8, 8-10, 10-12) — rules/digital.md
- SCR-08: Large tap targets (6-8) — rules/digital-screen.md
- SCR-09: A stray touch after a screen change is ignored (6-8, 8-10) — rules/digital-screen.md
- MOT-02: No visible "less than maximum" rewards (6-8, 8-10) — rules/motivation.md
- MOT-06: Praise what she did, never her as a person (6-8, 8-10, 10-12) — rules/motivation.md
- MOT-07: No inflated praise for ordinary successes (6-8, 8-10, 10-12) — rules/motivation.md
- MOT-15: From G3, no praise for an item that is easy for her (8-10) — rules/motivation.md
- MOT-20: A comment on her task, no grade beside it (10-12) — rules/motivation.md
- MOT-22: No controlling words, no outside reasons (10-12) — rules/motivation.md
- ETH-01: No ranking or comparison with another child (6-8, 8-10, 10-12) — rules/game-ethics.md
- ETH-02: No streaks and no call-back notifications (6-8, 8-10, 10-12) — rules/game-ethics.md
- ETH-04: Predictable rewards, no random draws (6-8, 8-10, 10-12) — rules/game-ethics.md
- SUP-01: No diagnosis, label, risk statement or norm (6-8, 8-10) — rules/struggling-learners.md
- SUP-06: Compared only with her own earlier results (6-8, 8-10, 10-12) — rules/struggling-learners.md
- SUP-13: Few items at a time, correct answers counted (6-8, 8-10, 10-12) — rules/struggling-learners.md
- SUP-19: After repeated errors, change the approach (6-8, 8-10, 10-12) — rules/struggling-learners.md
- SUP-33: No word on the certificate or a secondary stream (10-12) — rules/struggling-learners.md
- SUP-38: A goal is offered, never a deadline or pass line (10-12) — rules/struggling-learners.md
- SUP-09: No overlays, special fonts or brain training as reading help (6-8) — rules/struggling-learners-areas.md
- SUP-10: Follow the speech therapist on confused sounds (6-8) — rules/struggling-learners-areas.md
- MEA-01: Judge learning by a later check (6-8, 8-10, 10-12) — rules/measuring.md
- MEA-05: Enough first tries before a tap counts (6-8, 8-10, 10-12) — rules/measuring.md
- MEA-09: The right answer after a wrong one (6-8) — rules/measuring.md
- MEA-29: Known never rests on how many tries she needed (8-10, 10-12) — rules/measuring.md
- MEA-31: Her own restudy choices never remove the app's picks (8-10, 10-12) — rules/measuring.md
- MEA-17: No time limit in an adult's reading check (6-8) — rules/measuring-adult.md
- MEA-21: Accent or a speech sound is not an error (6-8, 8-10) — rules/measuring-adult.md
- MEA-22: No help and no sign during a check (6-8) — rules/measuring-adult.md
- REA-01: Only taught letters and patterns in a reading item (6-8) — rules/reading.md
- REA-07: Letters stay visible, no flashing (6-8) — rules/reading.md
- REA-08: Accuracy before speed in G1 word reading (6-8) — rules/reading.md
- REA-14: The pupil chooses texts, no level is shown (6-8, 8-10, 10-12) — rules/reading-texts.md
- REA-28: No speed target in fluency practice (8-10, 10-12) — rules/reading-texts.md
- WRI-06: No conclusion from weak handwriting in G1-G2 (6-8) — rules/writing.md
- WRI-14: No conclusion from weak handwriting from G3 (8-10) — rules/writing.md
- WRI-25: A verb set that rewards no shortcut (10-12) — rules/writing-verbs.md
- LAN-05: No hotspots, games or pop-ups during a told story (6-8) — rules/language.md
- LAN-06: A regional accent is never wrong when she speaks (6-8, 8-10, 10-12) — rules/language.md
- LAN-17: No sound under the voice of a listening text (8-10, 10-12) — rules/language.md
- LAN-13: No French score or level in G1-G2 (6-8) — rules/language-french.md
- LAN-22: No French score, level or deadline in G3-G4 (8-10) — rules/language-french.md
- LAN-27: No French pass line for one pupil (10-12) — rules/language-french.md
- LAN-28: French speaking judged on French, message and form apart (10-12) — rules/language-french.md
- MAT-14: From quarter past, a time names the coming hour (8-10) — rules/maths-measure.md
- OTH-26: Pitch items with clearly different tones, judged over several (8-10, 10-12) — rules/other-areas.md
- OTH-28: Creative work valued by process, never scored as a product (8-10, 10-12) — rules/other-areas.md
- OTH-40: An artwork interpretation accepts every reasoned answer (10-12) — rules/other-areas.md
- OTH-05: Never real personal details, not even as practice (6-8, 8-10) — rules/other-areas-digital.md
- OTH-31: No real brands in an advertising exercise (8-10, 10-12) — rules/other-areas-digital.md
- OTH-44: An AI exercise with fixed prompts, never an outside service (10-12) — rules/other-areas-digital.md
- OTH-13: A plain task area (6-8, 8-10, 10-12) — rules/other-areas-learning.md
- OTH-20: A feelings item accepts every fitting feeling (6-8, 8-10, 10-12) — rules/other-areas-learning.md
- OTH-21: Her own body or feeling is never scored (6-8, 8-10, 10-12) — rules/other-areas-learning.md
- OTH-23: A behaviour goal needs an adult who saw it (6-8, 8-10) — rules/other-areas-learning.md
- OTH-34: A bullying item ends with the steps against it (8-10, 10-12) — rules/other-areas-learning.md
- OTH-49: A boundary-crossing item ends with a trusted adult (10-12) — rules/other-areas-learning.md
- MYTH-01: Pupils learn best in their own learning style (6-8, 8-10, 10-12) — rules/myths.md
- MYTH-04: Brain Gym and movement training improve learning (6-8, 8-10, 10-12) — rules/myths.md
- MYTH-06: A "beelddenker" learns to read from pictures (6-8, 8-10, 10-12) — rules/myths.md
- MYTH-08: A dyslexia font makes reading easier (6-8, 8-10, 10-12) — rules/myths.md
- MYTH-09: Vision training or coloured overlays help reading (6-8, 8-10, 10-12) — rules/myths.md
- MYTH-10: Counting on fingers must be stopped (6-8) — rules/myths.md
- MYTH-11: Mirrored letters are a sign of dyslexia (6-8) — rules/myths.md

## Reading a rule

Each rule has a `statement` (a yes/no question; yes means the rule is met), `ages`,
`kind` (judgement, how-to or goal), `check` (where to look), `grade` and `sources`. Myth
rules ask whether the design has the feature the myth leads to; they are met when the
answer is **no**. Some myth rules mirror an evidence rule (their rationale says
"Mirrors ..."): report such a pair once, under the evidence rule, and mention the myth
there.

- Apply a rule only when the design touches its subject and the pupil's age is in its
  `ages`. Rules that do not apply are left out of the output. When the `statement` names
  a narrower group than `ages` ("a beginning reader", "in G1"), the statement decides.
  The same holds for the subject it names: a rule about a spoken instruction is left out
  when there is none, a rule about a word she must read and spell when nothing is
  spelled.
  The bands are exact: `6-8` = 6;0 to 7;11, `8-10` = 8;0 to 9;11, `10-12` = 10;0 to
  12;11. A pupil of 8;0 is in `8-10` only.
- Leads: all three bands are researched (waves 1 to 3). A rule whose top band (the highest
  band in its `ages`) is below `10-12` may carry `older`, which says what happens above
  that band:
  - `older: <ID>`: the named rule takes over from its lowest band above this rule's top
    band (`older: MEM-18` on a `6-8` rule: MEM-18 applies from 8;0);
  - `older: <ID> from 10-12`, only on a `6-8` rule: the named rule takes over from 10;0,
    so the rule stays a lead for 8;0 to 9;11 (`older: DEV-20 from 10-12`);
  - `older: none — <reason>`: the finding does not carry past the top band;
  - `older: none from 10-12 — <reason>`, only on a `6-8` rule: a lead for 8;0 to 9;11,
    left out from 10;0.
  A value may list several IDs; each takes over what its own statement asks.
  - For a pupil in any band: apply every rule whose `ages` hold her band. A rule whose top
    band is below hers is left out when an item of its `older` takes over at or below her
    band (the named rule then applies, by its `ages` or as a lead with its own `older`
    followed) or its `none` starts at or below her band. Otherwise apply it as a lead:
    judge it as any other rule, and say in its grade line "lead: the evidence stops at
    7;11" (top band `6-8`) or "lead: the evidence stops at 9;11" (top band `8-10`).
  - A warning rule applied as a lead still goes in Warnings.
- A rule for a particular pupil ("for a pupil with reading difficulties", "in speech
  therapy") applies only when the design (or the owner) says the pupil has that condition. If
  the design does not say, do not apply the rule; say so in the nearest entry, so the
  caller decides whether it applies. WIM-06 is the exception: it is judged unless the
  design or the child facts say she reads the instruction's words.
- Answer each applicable rule with exactly **met**, **not met** or **unclear**. No
  qualifiers such as "met (with a caution)"; put nuance in the reason.
- Walk the rule's `check` through the design as written, using only what it states.
  Three cases:
  - the design describes the area the rule is about (for example the full session flow)
    and the rule's required feature is absent from it, or a stated feature fails the
    check: **not met**, even if the designer might add something later;
  - the design does not describe that area at all (nothing about how an instruction is
    given, what happens after an error): **unclear**, phrased as a concrete open point
    the caller decides;
  - the design does not have the rule's subject at all (no levels, no rewards, no start
    screen in scope): leave the rule out, also when it carries `warning: yes`. A warning
    rule appears in Warnings only when it is not met or unclear on a subject the design
    actually has.
  A passing check is **met**. Never answer **met** for a property the design does not
  state. A known goal of ready-for-secondary-school says only that an earlier,
  prerequisite skill was practised; it never makes the design's own concept, procedure or
  items familiar to her: newness comes only from the design, else **unclear**. A property the design does not give of a feature it does state (how loud a
  sound is, how long an animation lasts) is **unclear**, never **not met** on a guess.
- A conditional step ("when the pupil does X, the app ...") is a feature of the design,
  not a fact about the pupil: judge the app's reaction, never assume she does X.
- A decision rule is judged the same way, on what the design states. Do not invent extra
  situations the statement does not ask about. If a wrong answer is impossible, walk the
  check on what happens when the pupil does not respond.
- For a decision rule (`origin: decision: owner`), show the rule's whole `research` (every
  source it cites) next to it, also when the research qualifies it. The decision stands.
- An instruction is spoken unless a rule of `digital.md` says when a written one may
  replace or join it; a written-only instruction for a beginning reader is judged by
  that rule.
- Advice must be concrete enough to act on: name the screen, step or wording to change.

## Output format

Reply with exactly the four sections below, in this order. No preamble (no "Mode: ..."
or list of loaded files), no extra sections, no closing remarks. Run together with
ready-for-secondary-school, each part opens with a heading that names only its skill. Name a trade-off between
two rules inside the advice of the entries concerned; report a gap in the rules in the
advice of the nearest entry.

1. **Warnings.** Every rule with `warning: yes` that is not met or unclear, first and set
   apart, as a full entry in the format of section 2 (reason, grade, advice). A warning
   is still advice, not a gate. If none apply, write "No warnings." and nothing else.
2. **Rules.** One entry per applicable rule, never several IDs in one entry:
   `RULE-ID title: met / not met / unclear`, then
   - reason: what in the design shows it (or what is missing);
   - grade: the rule's grade, always followed by the rule's `extrapolated: <reason>` and
     `secondary` when the rule carries them (never drop them), plus "inference" when the
     rationale says the design step or threshold is an inference or
     operationalisation, not tested (it is not a field: read each rule's rationale for
     it; an analogy or an extension is not an inference unless the rationale calls it
     one), then the rule's sources by S ID; "decision: owner" for decision rules, whose research goes here too;
   - advice: what to keep or change (for unclear: the open point the caller decides).
   Group the entries by rule file: `decisions.md` first, then the order of the table
   above, with all `MYTH-` rules in one last group "Myths" (a myth that mirrors an
   evidence rule is mentioned under that rule instead). Within a group put not met first,
   then unclear, then met. A rule already given in Warnings is not repeated.
3. **Goal advice.** What the design should be trying to achieve, from the `goal` rules
   and the purpose of the exercise. Which curriculum goal the exercise serves is
   ready-for-secondary-school's.
4. **Is the pupil actually learning?** Whether the design shows real learning: a check in
   a later session, new items, transfer to school work or daily life (see
   `measuring.md`), not just success inside the app. Say what is missing.

The reply has this shape (placeholders only):

```
## 1. Warnings
No warnings.   (the whole section when no warning rule is not met or unclear; else:)
<RULE-ID title>: not met | unclear
- reason: <what in the design shows it, or what is missing>
- grade: <grade>[, extrapolated: <reason>][, secondary][, inference][, lead: the evidence stops at <7;11 | 9;11>] (every marker the rule carries; inference from its rationale), sources: <the rule's S IDs>; or decision: owner and its whole research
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
## 4. Is the pupil actually learning?
<what shows real learning, and what is missing>
```

Before replying, check: every grade line carries the rule's `extrapolated` and
`secondary` text, its lead line when the rule is applied as a lead, and its sources by S ID; the groups follow the file order above;
each group runs not met, then unclear, then met; every `warning: yes`
rule that is not met or unclear is in Warnings; every entry's rule has the pupil's age in
its `ages` (exact bands above), or is a rule marked as a lead for an older pupil, and no rule whose top band is below hers is applied when its `older` takes over at or below
her band or its `none` starts there, while every other such rule in a loaded file whose
subject the design has, and whose statement's group includes her, is judged as a lead; no rule for a particular pupil is applied unless the design or the owner names that condition (the six `struggling-learners.md` rules the table names for every pupil are not such rules, and WIM-06 is judged unless the design or the child facts say she reads);
and every how-pupils-learn rule ID named in sections 3 and 4 also has an entry in
section 1 or 2.

For a pupil who finds it harder, apply `struggling-learners.md` (and
`struggling-learners-areas.md`; the six every-pupil rules of the table apply to every pupil) without diagnosing the pupil and without replacing a
speech therapist or the school's support: the skill never labels a pupil, and therapy
goals come from the therapist.

## How to read grades

Grades tell the workflow how safely a rule can be overridden, and with what reason.

| Grade | Meaning | Overriding |
|---|---|---|
| strong | consistent meta-analyses covering this age | needs a good reason |
| moderate | a meta-analysis, or consistent studies with a caveat | possible with a reason |
| limited | one or a few small studies, or evidence lowered a step | a judgement call |
| consensus | guidance, expert consensus or regulation, no direct test | follow unless there is a clear reason not to |

- **extrapolated**: the evidence comes from another age group or another language (for
  reading and spelling: mostly English, applied to Dutch). Treat it as weaker than its
  grade suggests for this pupil.
- **secondary**: the finding is known only through another author's summary; the grade
  was lowered one step.
- Sources with `type: commercial` (platform rules) are labelled as such when cited.
- Decision rules have no grade: they are values, not evidence.

When two rules pull in different directions, name both and give the trade-off instead of
choosing silently.

## What the skill does not do

- It does not block anything or mark a design as failed.
- It does not add rules or warnings of its own. A gap in the rules is reported as a gap,
  not filled with general opinion.
- It does not diagnose, compare a pupil with age norms or reading levels, or set therapy
  goals.
- It holds rules for `6-8`, `8-10` and `10-12` (G1 to G6), with no band left open; a pupil
  in secondary school is out of scope.

## Changing this skill

After any edit to `rules/*.md`, `sources.md` or this file, run
`python3 "${CLAUDE_SKILL_DIR}/scripts/check_rules.py"` and
`python3 -m unittest discover -s "${CLAUDE_SKILL_DIR}/scripts"`; fix every ERROR. Then run
the goals validator, which reads this skill's rule IDs:
`python3 "${CLAUDE_SKILL_DIR}/../ready-for-secondary-school/scripts/check_goals.py"`.
Python 3.9+, standard library only. Not needed when only using the skill.
