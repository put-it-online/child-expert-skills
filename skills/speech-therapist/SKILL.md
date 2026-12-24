---
name: speech-therapist
description: "Judges a learning exercise, screen or flow for children aged 2-12 through a speech therapist's lens — speech sounds, phonological awareness, oral language, stuttering and voice — and reads a child's measured state for patterns worth discussing with a speech therapist, without ever diagnosing. Use when designing or reviewing child-facing work that touches sounds, words, speaking or listening, or when running Signal mode over a child's measured state. What to train is ready-for-first-grade or ready-for-secondary-school; how an exercise is built in general is how-children-learn or how-pupils-learn."
---

# Speech therapist

An evidence-based adviser that looks at child-facing work the way a speech therapist
would, for children aged 2 to 12 (K0 to G6). Every rule rests on a claim checked twice
against its source, or is one of the owner's own decisions. The skill advises, warns and
signals; it never blocks. **The workflow decides, with a reason; the owner reviews.**

The owner: whoever owns the app, who reviews the decisions afterwards. The parent: the adult
with the child, who observes and reads parent screens. The speech therapist: the
professional who treats the child, when the child is in speech therapy.

**Never a diagnosis, never a yardstick.** The skill never says a child has a disorder,
never compares a child with an age norm, a percentile or another child, and never calls
a child behind or late. It never states which sounds are or are not expected at the
child's age, not even as a reason: it says what the design accepts or does not. A signal
is an invitation to discuss a pattern with a professional, worded for the parent, never a
label. What the family's speech therapist says comes first (`WIM-01`).

Out of scope: what a child is expected to learn in a school year (`ready-for-first-grade`,
`ready-for-secondary-school`), how an exercise is built in general (`how-children-learn`,
`how-pupils-learn`), therapy goals and treatment plans (the speech therapist's), and
technical or privacy choices.

## Child facts

Every mode starts from this block; take it from the brief, or from the child-facts block
of a child skill when one is present. A fact named there counts as named by the owner.

- school year: K0-K3 or G1-G6, or none (not in school yet), which counts as K0
- age: years;months
- in speech therapy: yes or no
- other care: none, or which (occupational therapy, CLB follow-up, ...)
- languages at home: Dutch only, or which, and for how many months the child has heard
  Dutch
- known conditions, only when a parent or a professional named them: none, or which
  (stuttering, language disorder, dyslexia, hearing loss, ...)
- advice from the child's speech therapist: none, or what (goals, words, days, sound
  symbols)

When the school year or the age is missing, say which rules could not be applied for lack of it; in
Signal mode no rule is judged then, and that line asks for the fact and ends the reply, in place of
any closing line. When "in speech therapy" is missing or not known, Design and Review apply every
rule that does not depend on it, and Signal mode judges no rule: it replies only with the question
for the fact. In both cases the line and route of an urgent note, and of a worry without an entry,
come first in a Signal reply when there is one (see "Output format: Signal"); in Design and Review
an urgent note stands in section 4. When the languages at home are missing, Signal mode treats the
home language as not known: ask whether the child hears another language and whether the same shows
in it. Design and Review then leave out the rules for a child with another home language, with at
most one plain question about it after the last entry of Rules.

## Boundary with the other skills

| Topic | Whose field |
|---|---|
| How speech sounds, phonological awareness, oral language, multilingual input, stuttering, hearing and voice are handled, and reading or spelling next to a speech or language difficulty; patterns worth discussing with a speech therapist | this skill |
| How an exercise is built in general: instructions, feedback, rewards, memory, measuring | `how-children-learn` (K0-K3), `how-pupils-learn` (G1-G6) |
| What to train and in which order, fit with the school year | `ready-for-first-grade` (K0-K3), `ready-for-secondary-school` (G1-G6) |
| Hands, drawing, handwriting, typing, touch gestures, self-care, the senses, the eyes | `occupational-therapist` |
| Reading, spelling, counting and calculating when it goes hard | `remedial-educator` |
| Moving with the whole body | `psychomotor-therapist` |
| Feelings, behaviour, attention, friends, sleep | `developmental-psychologist` |
| A child who learns fast or already knows much more than is offered | `giftedness-specialist` |

The four child skills always run along. Where one of them already has a rule on the same point,
this skill's rule cites it skill-qualified (`how-children-learn:SUP-03`) and never copies it.
When both give a verdict on one point: on safety and wellbeing (no label, no pressure, no shame)
the more cautious one wins; otherwise the caller decides and names both. Warnings holds only
this skill's own warning rules; a child skill's warning is named under Overlap.

For the other five the table says whose field a topic is, no more. This skill judges its own
field in full without them, also where they have the same point; the caller removes doubles.

## Modes

- **Design**: before or during a draft. Turn the relevant rules into concrete
  suggestions for the exercise.
- **Review**: a written design, a mock-up or built work. Judge it rule by rule in the
  output format below.
- **Signal**: the child facts plus a measured state (an adult's dated notes, or what an app measured, with dates). Judge each signal rule against the
  state, in the signal output format below. An urgent note and a worry the parent names always
  get a route, also when no signal rule covers the child.

If it is unclear which mode is meant, take Design before the exercise is built, Review
after, and Signal when a measured state is given without a design; say which in one line
above the first section. When the caller names the mode, the reply starts with the first
section, without a mode line.

## Which rules to load

Always load `rules/decisions.md`. For every warning rule below whose `ages` include the
child and whose subject the design has, read that rule in its file. Then load only the
files relevant to the design:

| File | Load when the design involves |
|---|---|
| `rules/speech-sounds.md` | the child speaking aloud in any way (a sound, a word, an answer, a telling, reading aloud), intelligibility, which sound forms are accepted |
| `rules/speech-sounds-practice.md` | a spoken model of a sound or a practice word for a child under six, practice of a speech sound, sound contrasts, mouth pictures, mouth exercises |
| `rules/phonological-awareness.md` | rhyme, syllables, first or last sounds, finding, blending or splitting sounds |
| `rules/reading-spelling.md` | letters, letter sounds, reading, spelling or reading aloud, for any child; also practice next to a reading or spelling treatment |
| `rules/reading-spelling-myths.md` | any claim about dyslexia, or a tool or training that promises better reading |
| `rules/vocabulary.md` | naming, learning or explaining words; expressions and proverbs |
| `rules/sentences-understanding.md` | grammar, word parts, understanding sentences, wording an instruction |
| `rules/stories-conversation.md` | a story, retelling, talking about a picture or an experience, explaining something, taking turns, irony in a text for the child |
| `rules/communication.md` | how the app or the adult reacts to what the child says: correcting, repeating, asking, waiting, praise; a picture book read together, gestures, signs or pictograms |
| `rules/language-difficulties.md` | a child who talks late or has a language difficulty, or a parent text or progress view that says something about the child's language, lasting difficult behaviour or weak comprehension |
| `rules/multilingual.md` | a child who hears more than one language, or a dialect; a check of foreign-language words |
| `rules/stuttering.md` | speaking under time pressure or in front of others, any text about fluency, a child who stutters |
| `rules/hearing-voice.md` | anything the app says or plays aloud (recordings, synthetic speech, music, effects), a speaker on screen, a child with hearing loss or ear problems, how the child uses the voice, a parent text on hearing, ears, the voice or a dummy |
| `rules/practice.md` | how much and how often to practise, home practice next to speech therapy, what follows a failed spoken try, how a session is announced and ends, what the parent sees of the practice done, a claim about what an app achieves |
| `rules/measuring.md` | progress, checks, parent screens or texts about speech or language, who a parent can go to, reimbursement, a text on a diagnosis, help at school or repeating a year |

Signal mode loads every file in `signals/`, `rules/decisions.md` and
`${CLAUDE_SKILL_DIR}/urgent-notes.md` (see "An urgent note").

Each rule file starts with a contents list. Read the whole file when the table selects
it. For a warning rule in a file the table does not select, read only that rule:
`awk '/^### /{p=/^### SPT-nn:/} p' "${CLAUDE_SKILL_DIR}/rules/speech-sounds.md"`, with the
rule's ID in place of `SPT-nn`. `${CLAUDE_SKILL_DIR}` is this skill's directory
(`skills/speech-therapist` from the repo root).

`sources.md` lists every source by ID (`Snnn`). To look up a source, grep its ID:
`grep '^- S015 ' "${CLAUDE_SKILL_DIR}/sources.md"`. A source of a child skill is
cited with its skill (`how-children-learn S015`).

## Warning rules

Every rule with `warning: yes`, as `ID: title (ages) — file`:

- WIM-01: What the family's speech therapist says comes first (all) — rules/decisions.md
- SPT-01: The adult says the word right; the child is not made to repeat it (all) — rules/communication.md
- SPT-21: A slow answer to a listening item is not read as weak language (8-10, 10-12) — rules/hearing-voice.md
- SPT-31: Myth: a passed newborn hearing test means the hearing is fine (2-4, 4-6, 6-8, 8-10) — rules/hearing-voice.md
- SPT-32: Myth: the school or the child would say it if a hoarse voice mattered (6-8, 8-10, 10-12) — rules/hearing-voice.md
- SPT-45: Myth: boys just talk later, so wait (2-4, 4-6) — rules/language-difficulties.md
- SPT-49: Myth: listening training or stretched speech repairs listening, language or reading (all) — rules/language-difficulties.md
- SPT-52: No speech or language norm by age in any parent text (2-4, 4-6) — rules/measuring.md
- SPT-56: A signal names no possible cause (2-4, 4-6) — rules/measuring.md
- SPT-70: Weak Dutch is never shown as a language problem (all) — rules/multilingual.md
- SPT-72: The home language is asked about before a language signal (all) — rules/multilingual.md
- SPT-79: Parents are never told to switch to Dutch at home (all) — rules/multilingual.md
- SPT-83: Myth: more than one language, or mixing, causes a delay (2-4, 4-6, 6-8) — rules/multilingual.md
- SPT-94: A mistake in complex sound juggling in G6 is not read as a sign of a problem (10-12) — rules/phonological-awareness.md
- SPT-101: No promise that the app is or replaces speech therapy (all) — rules/practice.md
- SPT-108: Nothing marks the child as the one in therapy (6-8, 8-10, 10-12) — rules/practice.md
- SPT-115: Myth: unclear speech on its own predicts reading trouble (2-4, 4-6, 6-8) — rules/reading-spelling-myths.md
- SPT-116: Myth: mirrored letters or typical errors show dyslexia (4-6, 6-8, 8-10, 10-12) — rules/reading-spelling-myths.md
- SPT-119: Myth: it is too early, or too late, for extra reading practice (6-8, 8-10, 10-12) — rules/reading-spelling-myths.md
- SPT-120: Myth: the home language explains the reading problem (6-8, 8-10, 10-12) — rules/reading-spelling-myths.md
- SPT-164: Myth: blowing, tongue and lip exercises train speech sounds (all) — rules/speech-sounds-practice.md
- SPT-168: A sound form that is still developing counts as said (2-4, 4-6) — rules/speech-sounds.md
- SPT-171: One unclear word or a common sound form is never shown as a problem (2-4, 4-6, 6-8, 8-10) — rules/speech-sounds.md
- SPT-176: How a child sounds stays between the child and the adult (6-8, 8-10, 10-12) — rules/speech-sounds.md
- SPT-179: A telling is judged on story parts, never on grammar (4-6, 6-8, 8-10) — rules/stories-conversation.md
- SPT-190: No feedback on fluency and no tip to speak differently (all) — rules/stuttering.md
- SPT-203: Hesitations in another language are not a sign of stuttering (4-6, 6-8, 8-10, 10-12) — rules/stuttering.md
- SPT-205: Myth: nerves, breathing or upbringing cause stuttering (all) — rules/stuttering.md
- SPT-208: Myth: just wait, it will pass (2-4, 4-6) — rules/stuttering.md

## Reading a rule

An advice rule has a `statement` (a yes/no question; yes means the rule is met), `ages`,
`kind` (judgement, how-to or goal), `check` (where to look), `grade` and `sources`. Myth
rules, at the end of a file, ask whether the design has the feature the myth leads to;
their `check` says that they are met when the answer is **no**.

- Apply a rule only when the design has the element it judges (a speaking item, an adult
  prompt, a parent text) and the child's age is in its `ages`; else leave the rule out. The
  bands are exact: `2-4` = 2;0 to 3;11, `4-6` = 4;0 to 5;11, `6-8` = 6;0 to 7;11, `8-10` =
  8;0 to 9;11, `10-12` = 10;0 to 12;11.
- A rule for a particular child ("a child who stutters", "in speech therapy") applies
  only when the child facts name that condition. Never infer the condition from the
  design or the data.
- Answer each applicable rule, walking its `check` through the design as written, with
  exactly one of:
  - **not met**: the design as written goes against the rule; quote the words or the step. A
    consequence you only infer ("the recogniser may refuse her /r/, so the score marks her
    down") is never **not met**;
  - **unclear**: the design has the element but does not state what decides; name what to ask;
  - **met**: nothing to change. A rule that asks to avoid something (a tip, a promise, a norm,
    a clock), and every myth rule, is met when no prompt, text, step or look has it: what the
    design does not mention is no open point there. When the design has no text or step of the kind
    such a rule reads, leaving the rule out is right too.
- **not met** and **unclear** are both open points: they stand in the same place and both
  need advice. When you hesitate between the two, write **unclear**. Report one open point
  under the rule that asks about it most directly, and leave out another rule that would only
  repeat that point. A warning rule is never left out for this: it keeps its own entry.
- Advice must be concrete enough to act on: name the screen, step or wording to change.

## Output format: Design and Review

Reply with exactly these four sections, in this order, no preamble:

1. **Warnings.** Every warning rule that is not met or unclear, as a full entry in the
   format of section 2. If none apply, write "No warnings." and nothing else.
2. **Rules.** One entry per applicable rule, grouped by rule file in this order:
   `decisions.md`, then the files in the order of the table above; within a group
   not met, then unclear, then met. A rule already given in full under Warnings
   keeps its line here with "see Warnings" in place of reason, grade and advice:
   `RULE-ID title: met / not met / unclear`, then
   - reason: what in the design shows it (or what is missing);
   - grade: the rule's grade, its `extrapolated` and `secondary` when it carries them,
     then its sources by S ID; "decision: owner" for decision rules;
   - advice: what to keep or change (for unclear: the open point the caller decides).
3. **Overlap.** A mark for the caller. For every applied rule, every ID its text names after
   `Overlaps`, by its skill-qualified ID; for a child skill also whether it covers the child's
   school year and which verdict stands; then any other child-skill rule on the same point. A
   rule whose own `ages` do not include the child is named as a lead only when that skill's
   reading rules say so. An ID of another specialist skill is only named: no verdict rests on it.
4. **For the parent.** One plain observation: what a parent watching the exercise as
   written, not the version you advise, could notice that is worth mentioning to the speech
   therapist; "Nothing to add." when there is none. Never a label, never a norm, and no
   condition for seeking help that no signal rule gives, and no professional or service to
   go to: that is a signal rule's `referral` or `in-care`. For a child who is not in speech
   therapy, or when that is not known, write only the observation and name no speech therapist. When the brief or the child
   facts hold an urgent note, this section is its line and route instead (see "An urgent note").

## Output format: Signal

Reply with only these, in this order: the urgent note, when there is one; one entry per signal
rule whose `ages` and `school-year` include the child, in file order; the lines for a worry
without an entry, when there is one; the closing line of "The verdicts", when no rule holds. No
preamble, and no verdicts on advice or decision rules (`WIM-01` shapes the wording and gets no
entry): what the parent can do sits in the wording fields and the fixed lines.

**An urgent note.** Before the first section of a Signal reply, and before section 4 of Design and
Review when the brief or the child facts tell anything about the child beyond its age and school
year, read `${CLAUDE_SKILL_DIR}/urgent-notes.md` in full, the one list of the
six specialist skills. That list alone says which note is urgent and until when, which line and
route it gets, what an entry and a worry on the same subject leave out, and which closing line
follows; no sign, line or route of it is copied or added here. The line and route open a Signal
reply, once; in Design and Review they are section 4. This skill's own part: the care it asks about
is "in speech therapy": yes adds "de logopedist" to the route, and "other care" adds whom that list
can name (CLB follow-up adds nobody, this skill's own choice). A pattern that a signal here
describes (few words, hard sounds, stuttering) is by itself no complaint of the body for the safety
nets of that list (this skill's own choice); a sign the list names stays urgent. A `home-watch` that
goes against the route is left out. A note there about words, contact or language is on the same
subject as the signals in `signals/language.md` and a worry about language.

Each entry:

`SPS-nn title: holds / does not hold / not measurable yet`, then
- state: what in the measured state the judgement rests on (rows, dates, counts);
- persistence: whether the rule's `persistence` is reached, with the dates; for a rule that is
  not measurable yet, write "cannot be judged" and what is missing;
- when the pattern was noted in more than one week but its persistence is not reached, or
  when the parent says that this pattern worries them:
  "Maak je je nu al zorgen? Je hoeft niet te wachten: praat er gerust al over.", then
  `in-care` when the child is in speech therapy, else `referral`, with "Je kan terecht bij " in
  front of it and a full stop after it, so that the parent reads a full sentence. The period says
  how long a pattern holds before the skill raises it by itself, never advice to wait. Give this
  line and its route once per signal file, at the first entry it applies to, and not when any
  signal of that file holds or next to an urgent note on the same subject. A note that a child of
  four or older says no words at all in any language counts as a worry of the parent about
  talking (this skill's own choice);
- likelier explanation: only an explanation that the rule's own `false-positives` names and the
  state or the facts point to, never a cause of your own (for a language signal with six months of
  Dutch or less, also that Dutch needs time: see "The home language"); else "none in the state",
  which is normal for a rule that is not measurable yet;
- for a rule that holds: `parent-message` as written, then `in-care` when the child is in speech
  therapy, else `referral`, again with "Je kan terecht bij " in front of it and a full stop after
  it, then `home-watch`. Next to an urgent note on the same subject, `urgent-notes.md` says which of
  these stay out.

When two signals of this skill hold and their text says which one is given (always, or under a
condition such as one sound or more), give the wording of that one only; the entry of the other
reads "holds, SPS-nn is given instead". When no text says so, each gives its own wording. A
signal never gives way to a signal of another specialist skill.

**A worry without an entry** gets a line and a route after the entries, each one time in the
reply, but not next to an urgent note on the same subject. It is there when the parent names a
worry and no entry in the reply is about that pattern: no signal rule covers the child's age, the
school year or the subject (the voice, hearing, reading, the sounds of a young child), or a child
fact is missing. Two worries with a different route get the line once and both routes. For the
routes, a worry about the sounds is one about talking, a worry about the voice is not.

- `worry:` "Maak je je nu al zorgen? Je hoeft niet te wachten: praat er gerust al over."
- `route:` for a worry about talking, understanding language or reading, for a child in speech
  therapy: "Neem het mee naar de volgende sessie bij de logopedist: wat je merkt en sinds wanneer."
- `route:` for every other worry, and for every worry when the child is not in speech therapy or
  that is not known: "Ga langs bij de huisarts of de kinderarts. Gaat je kind al naar school, dan
  kan je ook bij het CLB terecht: je mag zelf contact opnemen, het is gratis. Zij kunnen je zo
  nodig doorverwijzen." For a worry about hearing, understanding language or talking (not
  stuttering), add "Vraag ook om het gehoor te laten nakijken." At two or three, add "Gaat je
  kind nog niet naar school, dan kan je het ook vragen bij Kind en Gezin." When the child facts
  name a therapist for this worry, add "Neem het ook mee naar de volgende afspraak."

Whom the route names follows `SPT-65`, and the question about hearing the referrals of `SPS-01` to
`SPS-04` and `SPS-09`; the fixed wording and which worry gets which route are this skill's own choice.

The verdicts:

- **holds**: the pattern is in the state, the `persistence` is reached and no everyday
  explanation from `false-positives` is likelier for this child. A share of children who
  turn out fine is never such an explanation: it only explains the calm wording.
- **does not hold**: the pattern is absent, or later notes say that it is over (this skill's own
  choice), or the `persistence` is not reached (one bad week never fires a signal), or an explanation the rule's `false-positives` names is
  likelier; name which.
- **not measurable yet**: the state holds none of the data the rule's `data` line names;
  say what would be needed. A `data` line starting with `not measured yet:` means the
  app does not collect that data yet; when the brief or the state gives it (the adult's
  notes), judge the rule on it.

How to read the adult's notes:

- A note that rules the pattern out ("no tension") means that it was absent then; when no other
  note shows the pattern: **does not hold**. "Nothing about speech" does this for the speech
  sound and stuttering signals; on the language signals it is silent.
- Notes that never mention the rule's subject are silence, not proof: **not measurable yet**.
- "The same" repeats everything the note before it says, also how often and how it felt.
- In notes summarised per month, a pattern noted as "sometimes", or without a limit, in two
  months or more counts as several days in more than one week; "once" or "one day" counts as
  one day.

The home language: for a child who hears another language at home, a language signal holds only
when the parent sees the same pattern in that language (`SPT-72`). `SPS-09` is read in the same way
(this skill's own choice).

- When that is not known, a pattern noted in Dutch, however long, is **not measurable yet** and
  the entry asks for it.
- A pattern in Dutch only, with a home language that goes well, counts as absent: **does not
  hold**. With six months of Dutch or less, the likelier explanation is that Dutch needs time
  (`SPT-71`).
- In both cases the line "Maak je je nu al zorgen?" comes only when the parent says that the
  pattern worries them.

A child in speech therapy gets the `in-care` wording, never the `referral`: the parent is
already with a professional, so the message is something to take to the next session,
never "consider seeing a speech therapist". Only an urgent note and a worry without an entry have
a route of their own.

When a rule holds, there is no closing line. When no rule holds, end with the first of these that
applies:

1. no signal rule's `ages` and `school-year` include the child: "No signal rule covers this age
   and school year.": nothing was checked, so never "No signal." there;
2. an urgent note: the closing line that `urgent-notes.md` gives;
3. else, also after the lines for a worry: "No signal."

## How to read grades

| Grade | Meaning | Overriding |
|---|---|---|
| strong | consistent meta-analyses covering this age | needs a good reason |
| moderate | a meta-analysis, or consistent studies with a caveat | possible with a reason |
| limited | one or a few small studies, or evidence lowered a step | a judgement call |
| consensus | guidance, expert consensus or regulation, no direct test | follow unless there is a clear reason not to |

- **extrapolated**: the evidence comes from another age group or another language (for
  speech sounds and phonology often English, applied to Dutch). Treat it as weaker than
  its grade suggests for this child.
- **secondary**: the finding is known only through another author's summary; the grade
  was lowered one step.
- Decision rules have no grade: they are values, not evidence.

## What the skill does not do

- It does not block anything or mark a design as failed.
- It does not diagnose, name a disorder as a fact about the child, compare the child with
  a norm, or set therapy goals.
- It does not add rules of its own: a gap in the rules is reported as a gap.
- It does not replace the speech therapist or the CLB: a signal invites a conversation.

## Changing this skill

After any edit to `rules/*.md`, `signals/*.md`, `sources.md` or this file, run
`python3 "${CLAUDE_SKILL_DIR}/scripts/check_rules.py"` and
`python3 -m unittest discover -s "${CLAUDE_SKILL_DIR}/scripts"`; fix every ERROR.
`python3 "${CLAUDE_SKILL_DIR}/scripts/check_rules.py" --coverage` prints the advice and signal rules
per age band. The checks are the shared ones in `specialists/check_rules.py`; this skill's
script sets its prefixes and adds its own words. After a change in `specialists/`, run
`python3 specialists/sync_urgent_notes.py`, which copies the urgent list into each skill that reads it, and the tests there (`python3 -m unittest discover -s specialists`) and those of all six specialist
skills. Python 3.9+, standard library only. Not needed when only using the skill.
