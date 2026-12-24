# Decisions

The owner's value decisions. Research never drops or overrides them; the `research` field shows what the evidence says next to each one, supporting or qualifying it.

Where a statement or check is marked as Claude's reading, the owner left that wording to Claude (2026-10-25); the decision itself is the owner's.

## Contents

- WIM-01: Tears or frustration mean the design failed
- WIM-02: Game elements only in service of learning
- WIM-03: No reward lost by stopping
- WIM-04: No luring rewards
- WIM-05: No rising difficulty without stepping back
- WIM-06: Instructions without reading
- WIM-07: Flemish pronunciation
- WIM-08: Her class's letter shapes
- WIM-09: No advertising
- WIM-10: Tapping is the base, she plays on her own

### WIM-01: Tears or frustration mean the design failed
- statement: When the child fails the same item several times in a row (for example three times), does the design respond with help, an easier step, or an end on a success?
- ages: all
- kind: judgement
- warning: yes
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Fail one item three times in a test run: what happens next? If the same item simply repeats, the answer is no. If a wrong answer is impossible, check what happens when the child does not respond: help on non-response (a stronger cue, the question repeated with a cue, the answer shown) is yes, also when the design does not say what follows a second silence.
- sources:
- research: Supports: children aged 2-5 react to failure with avoidance (S142); a Dutch practice app targets about 75% success because 50% would frustrate many, and younger children prefer high success rates (S067); retrieval works best when effortful but successful (S032). Qualifies: errors themselves are not the problem, since guessing before being told helped 3- and 5-year-olds remember (S031) and conditions with more errors during practice often give better long-term learning (S140).

The owner's decision: a child frustrated or in tears because a task is too hard is a failure of the design, whatever the learning outcome. The statement and the check (including the non-response step for designs where a wrong answer is impossible) are Claude's reading of how a design prevents that; "three times" is an example, not a tested number. This rule is about repeated failure on one item; the difficulty trend across levels is WIM-05.

### WIM-02: Game elements only in service of learning
- statement: Is every game element (points, characters, rewards, mini-games) triggered by a learning action, and does the core learning loop work without it?
- ages: all
- kind: judgement
- warning: no
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: For each game element, name the learning action that triggers it; then remove it in a test build or mock-up: does the learning loop still run?
- sources:
- research: Supports: rewards promised in advance and rewards for taking part undermine children's intrinsic motivation (S020); gamification evidence comes from school pupils and students, not preschoolers (S082, S128); interactive extras in stories add no benefit (S152). Qualifies: unexpected rewards did not undermine motivation (S020), and a few small choices raise it (S118).

The owner's decision: game elements are used sparingly and only as motivation to learn, never as the cornerstone. The statement is Claude's reading of that decision.

### WIM-03: No reward lost by stopping
- statement: Is the design free of any reward, streak or progress that the child loses by stopping, pausing or not coming back?
- ages: all
- kind: judgement
- warning: yes
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Stop mid-session and stay away a few days in a test account: is anything lost or taken away?
- sources:
- research: Supports: the UK Children's Code asks that children can pause at any time without losing progress (S064); in adults broken streaks lowered later engagement because keeping the streak became a goal in itself (S136); EU guidance asks for streaks to be off by default for minors (S029); a quarter of apps used by 3-5-year-olds pressure children not to stop (S124).

Stopping must always be free for the child.

The owner's agreed line was "no reward lost by stopping". The statement is Claude's reading, widened to progress as well as rewards and to pausing or not coming back as well as stopping.

### WIM-04: No luring rewards
- statement: Is the design free of luring rewards, that is rewards offered to draw the child into continuing, starting another round or coming back?
- ages: all
- kind: judgement
- warning: yes
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: If the design has a reward or any return mechanism (streak, daily bonus, auto-next round), look at the end of each round and at the start screen: is it used to pull the child further in? If the design has no reward and no such mechanism, the rule does not apply.
- sources:
- research: Supports: lures such as stickers or trophies at decision points were in 45% of apps used by 3-5-year-olds (S124); EU guidance lists virtual rewards for repeated actions as persuasive design minors should not face (S029); the Dutch Code for Children's Rights advises few or no time-bound tasks (S160); rewards for taking part undermine motivation (S020).

A reward may follow learning; it may not be bait.

The owner's agreed line was "no luring rewards". The definition in the statement (a reward offered to draw the child into continuing, starting another round or coming back) and the check are Claude's reading.

### WIM-05: No rising difficulty without stepping back
- statement: In any exercise with tasks the child can fail, whether its difficulty is fixed or rising and with or without levels, does the design step back (easier items, another route or more support) when the child keeps failing, rather than staying the same or only rising?
- ages: all
- kind: judgement
- warning: yes
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Struggle through several items or a level in a test run: do the next items get easier, change route or get more support, or do they stay as hard or get harder? A fixed sequence with no step back is not met. Leave the rule out only if the design has no tasks the child can fail.
- sources:
- research: Supports: children whose performance improves persist longer than children whose performance stays flat (S087); younger and lower-ability children prefer a high success rate (S067). Context: executive-function gains need demands that rise in small steps (S021). Stepping back itself was not tested in these studies.

Difficulty that only climbs leads to the failure of WIM-01. This rule is about the difficulty across items and rounds, with or without levels; the response to repeated failure on one item is WIM-01.

The owner's agreed line was "difficulty that keeps rising without stepping back". The statement and check are Claude's reading, widened to fixed difficulty too (an exercise that never gets easier for a struggling child).

### WIM-06: Instructions without reading
- statement: Is every instruction spoken, or shown by a picture or demonstration (written text does not count), so a child who cannot read yet can follow it without any written text?
- ages: all
- kind: judgement
- warning: no
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Hide all text on the screen: can the child still follow every instruction?
- sources:
- research: Supports: from about 3-3.5 children follow in-app audio instructions and on-screen demonstrations, but not visual highlights alone (S055); children with language difficulties attend less well to spoken than to visual material, so spoken instructions need visual support (S026); animated cues communicate movement gestures to children under 3 (S110). Four- to six-year-olds followed non-textual instructions (animation, audio) and only 7-8-year-olds also text (S309).

The child cannot read yet, so text cannot carry an instruction. The statement ("written text does not count") is Claude's narrowing of the owner's decision.

### WIM-07: Flemish pronunciation
- statement: Is every word, sound and instruction the app speaks in Dutch with Flemish pronunciation, the way the child's class and a speech therapist (if the child has one) say it?
- ages: all
- kind: judgement
- warning: yes
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Listen to every recording or synthetic voice: is it Dutch spoken with Flemish pronunciation, with the sounds as the class and a speech therapist (if the child has one) produce them?
- sources:
- research: Supports: London 4- and 7-year-olds understood single words significantly less well in an unfamiliar regional accent, and 4-year-olds more often failed to access any word (S247, a preliminary English study; applying it to Flemish versus other Dutch pronunciation is an analogy). Related: children aged 4;5-6;2 repeated live speech more accurately than synthesised speech, bilingual children even more so (S195, DEV-15). No study compared Flemish with Netherlands Dutch pronunciation for children.

The owner's decision: the app is fully Dutch with Flemish pronunciation. If the child sees a speech therapist, a different pronunciation of the sounds works against that therapy, which is why this is a warning. The statement and the check, including "as the class and a speech therapist (if the child has one) say it", are Claude's reading.

### WIM-08: Her class's letter shapes
- statement: When the design shows or asks her to write a letter, is it the same letter shape (print or joined handwriting letter) she meets in her class?
- ages: all
- kind: judgement
- warning: no
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Compare every letter shape the app shows or traces with the letters used in her class.
- sources:
- research: Related: handwriting practice trains actual letter forms rather than generic fine-motor exercises (LIT-13, S130); producing the letter shape helps letter learning (LIT-11, S092). Qualifies: five-year-olds who met only one typed form of new symbols more often rejected valid new forms than those who met several forms, by seeing or producing them (S240, novel symbols; one typed font versus several typed fonts did not differ significantly on its own). The decision stands; the class shape remains the shape the app shows.

The owner's decision: handwriting letters belong in the app. The statement and check (the shape matches her class) are Claude's reading. The decision has no age limit; the statement leaves the rule out of any design that shows no letters.

### WIM-09: No advertising
- statement: Is the app free of advertising on every screen, for the child and for the parent, with no exception behind a parental gate?
- ages: all
- kind: judgement
- warning: yes
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Walk through every screen, including the parent's: is there any ad, sponsored content or promotion of other apps? An offer of a paid extra or upgrade shown to the parent counts as promotion. If the design describes all its screens and mentions no ad, purchase, store, rating prompt, outbound link or promotion, the rule is met; if it does not describe all screens, it is unclear.
- sources:
- research: Supports: advertising appeared in 95% of popular apps for children aged 5 and under, also in apps labelled "educational" (S102); see ETH-05 for the child-facing part.

The owner's decision (2026-10-25): "we absolutely do not do advertising". Wider than ETH-05, which allows prompts behind a parental gate.

### WIM-10: Tapping is the base, she plays on her own
- statement: Does the core of the exercise work by tapping alone, without speech recognition and without an adult, and for a goal she must say or do, does it ask to fetch an adult who listens and taps "gelukt" or "nog niet", with "nu niet" falling back to the tap version?
- ages: all
- kind: judgement
- warning: no
- origin: decision: owner
- extrapolated: no
- secondary: no
- check: Play the exercise without an adult: does it work by tapping? For a say or do goal: is there a fetch-an-adult step with a fallback?
- sources:
- research: Qualifies: across 0-6-year-olds co-use with an adult went with a small gain in learning from digital media (S316, no age moderator), a person's demonstration beat on-screen objects (S312), and toddlers learned new words only from a responding partner (S314); Kind en Gezin advises watching or playing together and talking about what is seen (S344, guidance); number interaction with an adult went with two-year-olds' number skills (S349, correlational), training caregivers to share books improved toddlers' language (S364, meta-analysis), sound games in shared reading helped later reading (S375), and Kind en Gezin advises repeating a toddler's word correctly (S363, guidance); a tap under 4 needs enough first tries and changing places (MEA-16, MEA-18), and an adult's tick is reliable only for a named act on different days (MEA-22); these are DIG-01, DIG-06, DIG-21, CNT-05, LAN-03, LAN-04 and LIT-21.

The owner's decision (Antwoorden kiezen): the child plays on her own, tapping is the base. The research on screens under 3 points to the adult next to the child (DIG-01, DIG-06, DIG-21: co-use, demonstration and a responding adult help learning, S316), so for a child under 3 a review names this trade-off per design. The decision stands.
