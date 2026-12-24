---
name: ready-for-secondary-school
description: "Decides what a learning exercise for pupils aged 6-12 (first to sixth grade of Flemish primary school) should train, at which school year and in which order, against the Flemish minimum goals, the school networks' curricula and research on how pupils of that age learn to read, write and do maths. Use when proposing the next goals for a pupil in G1-G6, mapping a draft exercise to its goals and prerequisites, or reviewing whether an exercise fits the pupil's school year, in the family learning app. How the exercise is built is how-pupils-learn; for a child in kindergarten see ready-for-first-grade."
---

# Ready for secondary school

An adviser on **what** an exercise for a pupil in primary school (G1 to G6, ages 6 to 12)
should train, at which school year and in which order. Every goal, order reason and rule
rests on a checked source. The skill advises and warns; it never blocks. **The workflow
decides, with a reason; the owner reviews.** How an exercise is built is `how-pupils-learn`;
this skill names its topics and never restates its rules.

The owner: whoever owns the app, who reviews the decisions afterwards. The parent: the adult
with the pupil, who observes and reads parent screens.

## Which files to read

| File | Read when |
|---|---|
| `build-order.md` | always in Plan; in Review for "Place in the build order" |
| `goals/<domain>.md` | for each goal ID you consider, map or review (in Plan: every build-order entry you pass while filling the places, and its prerequisites): prefix `RDG` dutch-reading, `WRT` dutch-writing, `ORA` dutch-oral, `NUM` maths-number, `MSP` maths-measure-space, `FRA` french, `WOR` world, `ART` arts, `PHY` physical, `DIG` digital-media, `LTL` learning-to-learn, `SEW` social-emotional |
| `rules/fit.md` | Review (all FIT rules), Design (FIT-02 defines "assumed") |
| `sources.md` | only to label a source (type, `jurisdiction`, `in-force`); grep the `G` ID |
| `../ready-for-first-grade/goals/<domain>.md`, `../ready-for-first-grade/build-order.md` | Plan for a G1 pupil (its goals with `G1` in `school-year`), and every skill-qualified prerequisite `ready-for-first-grade:<ID>` you pass |

Each goal file and `build-order.md` start with a contents list; read the whole file when
you load it. To look up a source, grep its ID:
`grep '^- G001 ' "${CLAUDE_SKILL_DIR}/sources.md"`. Cite IDs in the output.
`${CLAUDE_SKILL_DIR}` is this skill's directory (`skills/ready-for-secondary-school`
from the repo root).

**IDs live in their own skill.** The `NUM` goals here and the `NUM` goals of
`ready-for-first-grade` are different lists, also where a number is the same. An unqualified ID is always this skill's; a goal of the kindergarten
skill is always written skill-qualified: `ready-for-first-grade:NUM-06`.

## Child facts

Every request carries a child-facts block (all examples here are fictional):
```
age: 6;8 | school year: G1
curriculum of the class: OVSG Leer Lokaal; reading method: unknown; maths method: unknown
method letter order: unknown   (optional, G1: the reading method's letter sequence)
letters: seen in class m, r, o, p, aa; known m, o, r
known goals: ready-for-first-grade:NUM-01, ready-for-first-grade:ELT-11 for m; seen in class <ID>
speech therapy: no   (or: yes, therapist's targets: ...)
```

A pupil in a later year gets the same block, for example:
```
age: 9;3 | school year: G4
curriculum of the class: GO!; reading method: unknown; maths method: unknown
known goals: NUM-21, NUM-24, RDG-22; seen in class NUM-22
speech therapy: no
```

or, in the last year of primary school:
```
age: 11;2 | school year: G6
curriculum of the class: KOV Op.stap; reading method: unknown; maths method: unknown
known goals: NUM-43, WRT-34, FRA-01; seen in class FRA-03
speech therapy: no
```

The reading and maths methods are optional facts: unknown → the standard (the build order
as written; for letters, the research order in `build-order.md`). Never ask for them and
never hold work on them.

Per goal, "covered" means one of two things, and the block says which:

- **seen in class**: the class has offered it. It is not *known*.
- **known**: by the goal's `measure`: `tap` when the pupil answered it right without help
  on two different days; `adult` when the adult tapped "gelukt" on two different days;
  `none` when the parent saw the pupil do what the `statement` describes, unprompted, on
  two different days. With a list, either pattern counts. This is Claude's
  operationalisation, carried over from the kindergarten skill and not tested; when
  `how-pupils-learn` defines when an item counts as known, its rules decide.

The parent states both (later the app may supply *known*); never infer either from
session logs. On the known-goals line an ID is known unless marked `seen in class`.
A known letter covers its sound link (`ready-for-first-grade:ELT-10` and `ready-for-first-grade:ELT-11` for it).

**Missing facts** are named once, in one `NEEDS FACTS` reply, proposing nothing until
answered: **Plan** the school year and the known goals (may be "none"); **Design** the
school year; **Review** the school year and the known goals; the therapist's targets only
when speech therapy is stated. Never guess; any other missing fact gets a fallback, not a
question (list in `build-order.md`).

## Level and applicability

- **The school year decides** which skill applies and whether a goal applies, never age.
  A child in K0-K3 gets `ready-for-first-grade` (also at 6 or 7, for example in a repeated
  K3); a pupil in G1-G6 gets this skill. School years: `G1` to `G6`. `ages` records which
  age groups the evidence covers (`6-8`, `8-10`, `10-12`, `all`), not who may get it.
- **No official goals per year in G1-G3 and G5.** The Flemish minimum goals of primary
  school are set for the end of the fourth and the sixth year only. A goal's school year
  comes from a network curriculum that splits per year (the union when two disagree), else
  from the age the evidence gives (G1 = 6;0-6;11, G2 = 7;0-7;11, G3 = 8;0-8;11, G4 = 9;0-9;11, G5 = 10;0-10;11, G6 = 11;0-11;11). A school year is when a
  goal is offered, never a deadline.
- A goal **fits** when its prerequisites are known and it is not known itself. Being ahead
  of the class or the school year is never a reason for **not met**.

## Modes

If it is unclear which mode is meant, take Design before the exercise is built and Review
after, and say which.

### Plan ("what should the app train next?")

1. **In scope.** A goal is in scope when its latest `school-year` is the pupil's school
   year or later, with no upper limit (running ahead is allowed). For a **G1 pupil**,
   `ready-for-first-grade` goals with `G1` in their `school-year` are in scope too: they
   describe what a child brings into first grade, so none is lost in the first months.
2. **Candidates.** In-scope goals that are not known, whose prerequisites are all known,
   and that are practised `app` or `home` (`class`-only goals are left out).
3. **Kindergarten goals first.** For a G1 pupil, the in-scope `ready-for-first-grade`
   goals that are candidates come before this skill's candidates, in that skill's
   build-order position, cited skill-qualified (`ready-for-first-grade:NUM-06`); every
   goal ID inside their quoted build-order reason is skill-qualified too. They are
   "next", never "missing", "late" or "still to catch up".
4. **Missing earlier goals.** For an in-scope goal that is not known, each prerequisite
   that is not known is a candidate itself, whatever its school year or skill, when its
   own prerequisites are known (apply recursively). A skill-qualified prerequisite is
   read in `ready-for-first-grade`.
5. **Therapist's targets first.** In speech therapy, the therapist's targets take the
   first places (see Never a yardstick).
6. **Fill the places.** Output **at most three** places in all: after any therapist's
   targets, the kindergarten candidates of step 3, then this skill's candidates in
   build-order position. When no place holds a goal whose `measure` includes `tap`, the
   last place goes to the first such candidate in build-order position, so the app has a
   goal the pupil does and shows on screen; the other places keep their order (Claude's
   call, not tested).
7. **Each place** gives its ID and title, why now (its build-order reason with source
   IDs), its prerequisites, and where it is practised. Both skills number their sources
   from `G001`, so a source of the other skill is cited with its skill, e.g.
   `ready-for-first-grade G010`.

A Plan reply has this shape (placeholders only):

```
1. therapist target: "<the therapist's wording>"   (only when it matches no goal; targets come first)
2. ready-for-first-grade:<GOAL-ID title>
- why now: kindergarten goal with G1 in its school year, not known yet; <its build-order reason>
- prerequisites: <goal IDs, all known; or none>
- practised: <app | home>
3. <GOAL-ID title>
- why now: <its build-order reason, with G source IDs>
- prerequisites: ...
- practised: ...
```

### Design (a draft exercise)

Output: the goals it serves (IDs), and the goals it assumes (as FIT-02 defines it) that
the facts do not show as known. Design does not apply Plan's "fits" test: a served goal's
prerequisite that is not known is assumed only when FIT-02's check makes it so (the pupil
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
   - advice: what to keep or change of what this rule judges, never a build feature such as
     timers, feedback or read-aloud, also not under FIT-02, whose reason may cite the
     exercise's support and whose advice names only the goal to teach or support, never a
     feature to keep or change (for unclear: the
     open point the caller decides).
   Not met first, then unclear, then met; a rule already given in Warnings is not
   repeated. FIT-03 may be left out when no cited goal needs a label, FIT-05 when the
   exercise offers no kindergarten goal, FIT-07 when the pupil is not in G5 or G6; the
   other FIT rules are always judged.
3. **Place in the build order.** The goals served, their position, prerequisites known
   or not; a goal ahead of the class or school year is "ahead, allowed", with no advice
   to replace, postpone or swap it.
4. **Towards the next school year.** What the exercise contributes to what the class
   builds on next, no claims beyond its goals (FIT-06).

A `how-pupils-learn` topic (boundary table below, or the `how:` IDs of the goal's
`practise` line) is named once, by its `how:` rule ID or, when no ID covers it, by its
topic name in the boundary table, and referred there.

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
## 4. Towards the next school year
<what the exercise contributes, within its goals>
```

## Never a yardstick

Goals steer what the app offers, never how the pupil is judged. No output, in any mode,
says "behind" (in any sense, also "the goal behind RDG"), "achterstand", "should
already", "expected by now" (also negated: "never ... should already" counts), or
compares the pupil with an age, a group, a class or a norm. No output names a reading
level (AVI, DMT, E3-M8 or any other), a percentile or a norm score, as a mark or as a
goal. The school year only orders goals; a goal not yet known is "next". The minimum
goals are set for the population (end of G4 and G6), never as a mark for one pupil
(FIT-04). Statistics in a rule's reason are evidence, not a mark for the pupil.

Before replying, in every mode, search the draft for "behind", "achterstand", "should
already", "expected by now", "reading level", "leesniveau" and "AVI", and rephrase every
hit, also a spatial one ("the goal under the overview bar", not "behind" it).

In speech therapy, the oral-language goals (all `ORA` goals) and the sound-awareness
goals of `ready-for-first-grade` follow the therapist's targets, none of the skill's own.
In Plan the targets take places first. A target matches a goal when both have the same
action and object (what the pupil does with what); circumstances on either side and a
narrower focus are ignored; "closest" is no match. A match goes under the goal ID, the
therapist's wording quoted once, else verbatim as "therapist target". Missing targets:
name them once in a `NEEDS FACTS` reply.

## Boundaries

**With the kindergarten pair: the school year decides.** A child in K0-K3 gets
`how-children-learn` and `ready-for-first-grade`; a pupil in G1-G6 gets `how-pupils-learn`
and this skill. `ready-for-first-grade` keeps its `K3, G1` goals (what a child brings into
first grade); this skill reads them for a G1 pupil (Plan step 1) and cites them
skill-qualified. For a K3 child, `ready-for-first-grade` may run ahead into this skill's
goals with `G1` in their `school-year`, labelled "ahead, allowed"; the build is then still
judged by the kindergarten pair.

**With how-pupils-learn: what versus how.**

| Topic | Owner |
|---|---|
| Whether an instruction may be written instead of spoken | how-pupils-learn |
| Order of graphemes and sounds within a teaching sequence; Flemish pronunciation | how-pupils-learn |
| Spacing, retrieval and review of known items | how-pupils-learn |
| When an item counts as known; adult-judged checks | how-pupils-learn |
| Feedback, rewards, timers and speed scores | how-pupils-learn |
| A score, percentage, pass mark or deadline set against a goal, a school year or an end-of-primary test | this skill (FIT-04, FIT-07) |
| Other norms, labels and diagnoses on screen or in a parent report; therapy goals | how-pupils-learn |
| Which goal an exercise serves, prerequisites, place in the build order, level for the school year | this skill (`rules/fit.md`, `goals/<domain>.md`, `build-order.md`) |
| What a pupil is offered per school year, by whose authority | this skill (`goals/<domain>.md`) |

**Used together.** A full review of an exercise uses both skills, each in its own Review
mode with its own four sections. This skill names a how-pupils-learn topic once, by rule ID or boundary-table topic;
how-pupils-learn gives it its verdict. Neither repeats the other's verdicts.
how-pupils-learn takes the pupil's age and any speech therapy or difficulty from this
skill's child-facts block when one is present. A condition named in that block counts as
named by the owner.

## Reading a goal

- `statement`: what the pupil does, observable; the pass/fail check. Numbers after "e.g."
  are the app's own operationalisation, never quoted as the goal or a norm; they set no
  fixed pass line, the parent judges the qualitative criterion. A statement never names
  a reading level.
- `school-year`: the years the goal is offered, by the route its entry states: a network
  curriculum per year (`curriculum`), else the evidence age.
- `goal-origin`: by whose authority the goal stands.
  - `official-to-reach: MD-BAO-2025 <code>`: a Flemish minimum goal, set for the end of
    G4 or G6 and "to reach" at population level (Dutch and maths at the end of G6 at
    individual level). Never a mark for one pupil. Only goals with `G4` or `G6` in their
    school year carry it.
  - `curriculum: <network> <version> <ref>`: one network's curriculum (OVSG, GO!, KOV);
    label it so when cited (FIT-03). Curricula still awaiting final approval say so in
    their source's `version`.
  - `mapped`: a Dutch goal, always `extrapolated`; `research`: chosen from studies.
- `predicts`: how strongly the skill relates to later reading, writing or maths, as the
  cited studies report it: `strong`, `moderate`, `weak`, `unknown`. A predictor is never
  a label for a pupil.
- `trainable`: `lasting` (an effect still present at a follow-up of months),
  `short-term` (effect right after training; follow-up absent or fading), `unknown`.
- `predicts-grade`, `trainable-grade`: strong, moderate, limited, consensus.
  `extrapolated`: evidence from another age group, language or country; treat it as
  weaker than its grade. `secondary`: known only through another author.
- Sources with `type: method` or `commercial` are commercial and labelled so when cited.
- `prerequisites`: goal IDs that must be known before this goal fits (`none` when none);
  a goal of the kindergarten skill is skill-qualified.
- `practise`: what an exercise for this goal has the pupil do; after `how:`, the
  how-pupils-learn rules that govern building it. Cite those IDs in Design and Review
  instead of judging the build.
- `practised`: `app`, `home` (off screen, with the parent) or `class`.
- `measure`: how the app can truly show the goal is known: `tap` (an on-screen answer the
  pupil gives alone: tapping, dragging, or typing on an on-screen keyboard where the
  goal's evidence shows the pupil can type it), `adult` (an adult watches or listens and
  taps "gelukt" or "nog niet"), or `none` (neither can; the goal is trained but counts for
  no milestone). A list means either pattern fits. Reading aloud, speaking and handwriting
  quality are never `tap`.

## What the skill does not do

- It does not block, test, screen or fail a pupil, nor judge how an exercise is built.
- It adds no goals or rules of its own; a gap is reported as a gap.
- French has no G1-G4 goal, on purpose: language initiation and the optional French
  offer from G3 carry no goals; French is compulsory in G5 and G6, and its goals start
  there (`goals/french.md`).
- Most goals rest on curricula and the minimum goals for the end of G4 and G6, with
  `predicts: unknown`; some reading, oral language and number goals carry Dutch-language
  or meta-analytic evidence.
- G1 to G6 are researched (waves 1 to 3). The skill stops at the end of primary school:
  it holds no secondary-school goals and never advises a secondary-school stream (FIT-07).

## Changing this skill

After any edit to `goals/`, `build-order.md`, `rules/fit.md`, `sources.md` or this file,
run `python3 "${CLAUDE_SKILL_DIR}/scripts/check_goals.py" --coverage` and
`python3 -m unittest discover -s "${CLAUDE_SKILL_DIR}/scripts"`; fix every ERROR.
Python 3.9+, standard library only. Not needed when only using the skill.

Official and curriculum sources go stale 180 days after `checked` (validator fails):
re-check them on the Staatsblad, onderwijsdoelen.be and the network sites, and update
`checked`, `in-force` and the goals concerned in one change.
