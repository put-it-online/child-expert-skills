---
name: ready-for-first-grade
description: "Decides what a learning exercise for children aged 2-7 should train, at which school year and in which order, against the Flemish official goals, the school networks' curricula and research on what predicts a good start in first grade. Use when proposing the next goals for a child in kindergarten, mapping a draft exercise to its goals and prerequisites, or reviewing whether an exercise fits the child's school year, in the family learning app. How the exercise is built is how-children-learn; a full review of an exercise uses both. From first grade see ready-for-secondary-school."
---

# Ready for first grade

An adviser on **what** an exercise for a child aged 2 to 7 should train, at which
school year and in which order. Every goal, order reason and rule rests on a checked
source. The skill advises and warns; it never blocks. **The workflow decides, with a reason; the owner reviews.** How an exercise
is built is `how-children-learn`; this skill cites its rules by ID and never restates them.

The owner: whoever owns the app, who reviews the decisions afterwards. The parent: the adult with the child, who
observes and reads parent screens.

## Which files to read

| File | Read when |
|---|---|
| `build-order.md` | always in Plan; in Review for "Place in the build order" |
| `goals/<domain>.md` | for each goal ID you consider, map or review (in Plan: every build-order entry you pass while filling the places, and its prerequisites): prefix `ORL` oral-language, `ELT` early-literacy, `NUM` numeracy, `FMS` fine-motor, `ATT` attention, `SEW` social-emotional |
| `rules/fit.md` | Review (all FIT rules), Design (FIT-02 defines "assumed") |
| `sources.md` | only to label a source (type, `jurisdiction`, `in-force`); grep the `G` ID |
| `../ready-for-secondary-school/build-order.md` and its `goals/<domain>.md` | Plan for a K3 child once this skill's candidates leave a place free (Plan step 1), for the order and facts of the goals that run ahead |

Each goal file and `build-order.md` start with a contents list; read the whole file when
you load it. To look up a source, grep its ID:
`grep '^- G015 ' "${CLAUDE_SKILL_DIR}/sources.md"`. Cite IDs in the output.
`${CLAUDE_SKILL_DIR}` is this skill's directory (`skills/ready-for-first-grade` from the repo root).

## Child facts

Every request carries a child-facts block (all examples here are fictional):
```
age: 5;9 | school year: K3
curriculum and methods of the class: OVSG Leer Lokaal; reading method in G1: unknown
method letter order: unknown   (optional: the class method's letter sequence)
letter shape: print letters
letters: seen in class m, r, o, p; known m, o
known goals: ORL-05, ORL-06, NUM-01, NUM-02, ELT-11 for m; seen in class NUM-03
speech therapy: no   (or: yes, therapist's targets: ...)
```

Per goal, "covered" means one of two things, and the block says which:

- **seen in class**: the class has offered it. It is not *known*.
- **known**: for letters (ages 4 and up), as MEA-12 and MEA-13 define it. For other
  goals, by the goal's `measure`: `tap` as MEA-11 defines it, with MEA-16 and MEA-18 to
  MEA-21 for `2-4` and MEA-12 and MEA-13 from 4; `adult` when the adult tapped "gelukt" on
  two different days (MEA-22); `none` when the parent saw the child do
  what the `statement` describes, unprompted, on two different days (Claude's
  operationalisation, not tested). With a list, either pattern counts.

The parent states both (later the app may supply *known*); never infer either from
session logs. On the known-goals line an ID is known unless marked `seen in class`. A
known letter covers its sound link (ELT-10, ELT-11 for it); writing it is a goal of
`ready-for-secondary-school` (`ready-for-secondary-school:WRT-01`), known only when the
known-goals line says so.

**Missing facts** are named once, in one `NEEDS FACTS` reply, proposing nothing until answered:
**Plan** the school year and the known goals and letters (may be "none"); **Design** the
school year; **Review** the school year and the known goals and letters; the therapist's
targets only when speech therapy is stated. Never guess; any other missing fact gets a
fallback, not a question (list in `build-order.md`).

## Level and applicability

- **The school year decides** whether a goal applies, never age: a child of 6;2 in K3
  gets the K3 goals. School years: `K0` (entry class), `K1`, `K2`, `K3`. `G1` appears only
  in a goal's `school-year` (what a child brings into first grade); a pupil in G1 gets
  `ready-for-secondary-school` (see Boundary with ready-for-secondary-school). `ages` records which age groups the evidence covers, not who may get it.
- **Not yet in school.** `school year: none (not in school)` is a stated school year, not
  a missing one: plan the child as `K0`, and never ask about the school year again.
- A goal **fits** when its prerequisites are known and it is not known itself. Being
  ahead of the class or the school year is never a reason for **not met**.

## Modes

If it is unclear which mode is meant, take Design before the exercise is built and Review after, and say which.

### Plan ("what should the app train next?")

1. **In scope.** A goal is in scope when its latest `school-year` is the child's school
   year or later, with no upper limit (running ahead is allowed): a goal whose latest
   year is K2 is out of scope for a K3 child, the letter group may come for a K1 child. For a K3
   child, `ready-for-secondary-school` goals with `G1` in their `school-year` whose
   prerequisites are known are candidates too, after this skill's own candidates, in
   that skill's build-order position, cited skill-qualified
   (`ready-for-secondary-school:RDG-05` at every mention, also a repeat or one named in passing) and labelled
   "ahead, allowed"; the build is still judged by `how-children-learn`.
2. **Candidates.** In-scope goals that are not known, whose prerequisites are all known,
   and that are practised `app` or `home` (`class`-only goals are left out; none exist
   at present).
3. **Missing earlier goals.** For an in-scope goal that is not known, each prerequisite
   that is not known is a candidate itself, whatever its school year, when its own
   prerequisites are known (apply recursively): that is how a missing earlier goal is
   proposed.
4. **Therapist's targets first.** In speech therapy, the therapist's targets take the
   first places (see Never a yardstick).
5. **Fill the places.** Output **at most three** places in all: after any therapist's
   targets, the first candidates in build-order position. The letter group takes one
   place (see Letter goals). When no place holds a goal whose `measure` includes `tap`,
   the last place goes to the first such candidate in build-order position, so the app
   has a goal the child does and shows on screen; the other places keep their order
   (Claude's call, not tested).
6. **Each place** gives its ID and title, why now (its build-order reason with source
   IDs), its prerequisites, and where it is practised. A `home` goal's parent part
   follows DIG-01 and related rules. Both skills number their sources from `G001`, so a
   source of the other skill is cited with its skill, e.g. `ready-for-secondary-school G003`.

A Plan reply has this shape (placeholders only):

```
1. therapist target: "<the therapist's wording>"   (only when it matches no goal; targets come first)
2. <GOAL-ID title>
- why now: <its build-order reason, with G source IDs>
- prerequisites: <goal IDs, all known; or none>
- practised: <app | home; for home, the parent's part follows DIG-01>
3. <the next letter>: ELT-11 <title>, ELT-10 <title>
- why now: ...
- prerequisites: ...
- practised: ...
```

### Design (a draft exercise)

Output: the goals it serves (IDs), and the goals it assumes (as FIT-02 defines it) that
the facts do not show as known. Design does not apply Plan's "fits" test: a served goal's
prerequisite that is not known is assumed only when FIT-02's check makes it so (the child
needs it unaided before the exercise's own support); otherwise it is practised, not
assumed, and the served goal is not called "not fitting".

### Review (a written design or built exercise)

Reply with exactly these four sections, in this order; no preamble, no extra sections,
no closing remarks:

1. **Warnings.** Every `warning: yes` FIT rule that is not met or unclear, as a full
   entry in the format of section 2. If none apply, write "No warnings." and nothing
   else.
2. **Rules.** One entry per FIT rule, never several IDs in one entry:
   `FIT-ID title: met / not met / unclear`, then
   - reason: what in the exercise shows it (or what is missing);
   - grade: the rule's grade, always followed by its `extrapolated` and `secondary`;
   - advice: what to keep or change (for unclear: the open point the caller decides).
   Not met first, then unclear, then met; a rule already given in Warnings is not
   repeated. FIT-03 and FIT-05 may be left out: FIT-03 when no cited goal needs a
   label, FIT-05 outside its `ages`; FIT-01, 02, 04 and 06 are always judged.
3. **Place in the build order.** The goals served, their position, prerequisites known
   or not; a goal or letter ahead of the class or school year is "ahead, allowed", with
   no advice to replace, postpone or swap it.
4. **Towards first grade.** What the exercise contributes to the start of first grade,
   no claims beyond its goals (FIT-06).

A `how-children-learn` topic (boundary table below) is named once with its rule ID,
referred there.

A Review reply has this shape (placeholders only):

```
## 1. Warnings
No warnings.   (the whole section when no warning rule is not met or unclear; else:)
<FIT-ID title>: not met | unclear
- reason: <what in the exercise shows it, or what is missing>
- grade: <grade>; extrapolated: <the rule's text>; secondary: <the rule's text>
- advice: <what to keep or change; for unclear, the open point the caller decides>
## 2. Rules
<FIT-ID title>: not met | unclear | met
- reason: ...
- grade: ...
- advice: ...
## 3. Place in the build order
<goal ID>: <position in the build order>; prerequisites: <known or not>
## 4. Towards first grade
<what the exercise contributes to the start of first grade, within its goals>
```

## Letter goals

ELT-11 and ELT-10, the letter-sound links, form `group:letter-sounds`: one fixed place
in the build order (stage K2, its earliest member's), one letter at a time. In Plan the
group fills one of the three places: the next letter in the per-child order whose sound
is not known, with ELT-11 and ELT-10 (recognising before naming, LIT-03). Per-child
order: class letters follow the class, letters ahead of it the `method letter order`,
without either the skill's fixed research order (LIT-14, LIT-04), labelled in output
"the skill's own order, not tested"; a known letter is never proposed again or moved
back. Writing a letter and reading or writing words of known letters are first-grade goals
of `ready-for-secondary-school` (details: `build-order.md`).

## Never a yardstick

Goals steer what the app offers, never how the child is judged. No output, in any mode,
says "behind" (in any sense, also "the goal behind ELT-10"), "achterstand", "should already", "expected by now" (also
negated: "never ... should already" counts), or compares the child with an age or a group. The school
year only orders goals; a goal not yet known is "next" (population-level goals, G052,
FIT-04). No output quotes a goal's milestone ages or population percentages; statistics
in a rule's reason are evidence, not a mark for the child.

Before replying, in every mode, search the draft for "behind", "achterstand", "should
already" and "expected by now", and rephrase every hit, also a spatial one ("the goal
under the overview bar", not "behind" it).

In speech therapy, the oral-language and sound-awareness goals (all `ORL` goals, ELT-01
to ELT-06, ELT-09, ELT-30, ELT-38 to ELT-41) follow the therapist's targets, none of the skill's own (SUP-09);
letters follow the per-child order (class, method, research order; pronunciation:
WIM-07). In Plan the targets take places first. A target matches a goal when both have
the same action and object (what the child does with what); circumstances on either side
(material, setting, "read aloud", "in their own words") and a narrower focus are
ignored; "closest" is no match. Example (fictional): "vertelt een prentenverhaal na in
de juiste volgorde" matches ORL-10 "Retells the main events of a story": retell, story.
A match goes under the goal ID, the therapist's wording quoted once, else verbatim as
"therapist target". Other places follow the build order; missing targets: name them once in a `NEEDS FACTS` reply.

## Boundary with ready-for-secondary-school

The school year decides: a child in K0-K3 gets this skill and `how-children-learn`; a pupil
in G1-G6 gets `ready-for-secondary-school` and `how-pupils-learn`. This skill keeps its
`K3, G1` goals (what a child brings into first grade), which `ready-for-secondary-school`
reads for a G1 pupil. A goal of the other skill is always cited skill-qualified.

## Boundary with how-children-learn

For rows owned by how-children-learn, the `File` is in
`${CLAUDE_SKILL_DIR}/../how-children-learn/`; rows owned by this skill name files of this skill.
DIG-01, cited in Plan, is in how-children-learn's `rules/digital.md`. Read a how-children-learn rule only when you
need its wording (the definition of *known*: MEA-12 and MEA-13 for letters, MEA-16 for a tap under 4); otherwise
cite the ID. To read one rule:
`awk '/^### /{p=/^### MEA-12:/} p' "${CLAUDE_SKILL_DIR}/../how-children-learn/rules/measuring.md"`.

| Topic | Owner | Rules | File |
|---|---|---|---|
| Letter shape of the class | how-children-learn | WIM-08 | `rules/decisions.md` |
| Flemish pronunciation; letters by their sound | how-children-learn | WIM-07, LIT-07 | `rules/decisions.md`, `rules/literacy.md` |
| Order of sounds within a teaching sequence | how-children-learn | LIT-03, LIT-04, LIT-05, LIT-14 | `rules/literacy.md` |
| Picture names known before a sound task | how-children-learn | LIT-10 | `rules/literacy.md` |
| Wrong options from learned letters | how-children-learn | SND-10 | `rules/initial-sound.md` |
| When an item counts as known | how-children-learn | MEA-10 to MEA-13, MEA-16 to MEA-23 | `rules/measuring.md` |
| Age norms on screen or in a parent report; therapy goals | how-children-learn | SUP-08, SUP-09 | `rules/struggling-learners.md` |
| Which goal an exercise serves, prerequisites, place in the build order, level for the school year | this skill | FIT rules | `rules/fit.md`, `goals/<domain>.md`, `build-order.md` |
| What a child is expected to reach per school year, by whose authority | this skill | goals | `goals/<domain>.md` |

**Used together.** A full review of an exercise uses both skills, each in its own Review
mode with its own four sections. ready-for-first-grade names a how-children-learn topic
once by rule ID; how-children-learn gives that rule its verdict. Neither repeats the
other's verdicts. how-children-learn takes the child's age and any speech therapy or
difficulty from ready-for-first-grade's child-facts block when one is present. A
condition named in that block counts as named by the owner.

## Reading a goal

- `statement`: what the child does, observable; the pass/fail check. Numbers after "e.g."
  are the app's own operationalisation, never quoted as the goal or a norm; they set no
  fixed pass line, the parent judges the qualitative criterion.
- `goal-origin`: by whose authority the goal stands.
  - `official-to-reach` / `official-to-pursue: <framework> <code>`: a Flemish minimum
    goal (`MD-BAO-2025`) or old developmental goal (`OD-...`), always end of K3. "To
    reach" (vocabulary, listening, number sense) is set at population level; "to pursue"
    is what schools pursue. Neither is a mark for one child.
  - `curriculum: <network> <version> <ref>`: one network's curriculum (OVSG, GO!); label
    it so when cited (FIT-03). Attitude and physical-education goals are mandatory only
    from 2027-28 (G056, G057); until then they stand on the OVSG curriculum (inferred:
    OVSG says Leer Lokaal shows the to-pursue minimum goals; the learning line was not
    read), or on the old developmental goals where one exists (G055), and say "official
    from 2027-28". Intermediate K0-K2 steps are never official.
  - `mapped`: a Dutch goal, always `extrapolated`; `research`: chosen from studies.
- `predicts`: how strongly the skill relates to reading, writing or maths in first grade
  or later, as the cited studies report it: `strong` (the strongest kindergarten
  predictors, about r = .45 or more, or a direct effect in a Dutch-language study),
  `moderate` (about r = .35 to .45, or a unique predictor), `weak` (lower, or weaker than
  the alternatives), `unknown`. A predictor is never a label for a child.
- `trainable`: `lasting` (an effect still present at a follow-up of months),
  `short-term` (effect right after training; follow-up absent or fading), `unknown`.
- `predicts-grade`, `trainable-grade`: the grades of how-children-learn (strong,
  moderate, limited, consensus). `extrapolated`: evidence from another age group,
  language or country; treat it as weaker than its grade. `secondary`: known only
  through another author.
- Sources with `type: method` are commercial and labelled so when cited.
- `prerequisites`: goal IDs that must be known before this goal fits (`none` when none).
- `group`: the goal belongs to a group placed once in the build order
  (`group:letter-sounds`, see Letter goals).
- `practise`: what an exercise for this goal has the child do; after `how:`, the
  how-children-learn rules that govern building it. Cite those IDs in Design and Review
  instead of judging the build.
- `practised`: `app`, `home` (off screen, with the parent) or `class`.
- `measure`: how the app can truly show the goal is known: `tap` (a tap answer shows it), `adult`
  (an adult watches or listens and taps "gelukt" or "nog niet"), or `none` (neither can; the goal
  is trained but counts for no milestone). A list means either pattern fits.
- `leer-lokaal-phase`: OVSG's phase (1 = up to K2, 2 = K3 and G1), from `school-year`.

## What the skill does not do

- It does not block, test, screen or fail a child, nor judge how an exercise is built.
- It adds no goals or rules of its own; a gap is reported as a gap (thin at 2-4:
  social-emotional, attention and early literacy; most K0-K2 goals rest on curricula and
  screening items, with `predicts: unknown`).

## Changing this skill

After any edit to `goals/`, `build-order.md`, `rules/fit.md`, `sources.md` or this file,
run `python3 "${CLAUDE_SKILL_DIR}/scripts/check_goals.py" --coverage` and
`python3 -m unittest discover -s "${CLAUDE_SKILL_DIR}/scripts"`; fix every ERROR.
`check_goals.py` also runs the privacy check over this skill and how-children-learn. Python 3.9+, standard library only. Not needed when only using the
skill.

Official and curriculum sources go stale 180 days after `checked` (validator fails):
re-check them on the Staatsblad and onderwijsdoelen.be and update `checked`, `in-force`
and the goals concerned in one change.
