# Child expert skills

Information about how children of 2 to 12 grow and learn, for use with an AI assistant such as Claude. Each answer or piece of advice is based on named sources and says how strong the evidence is.

There are two ways in:

- **[For parents](#for-parents)**: ask an everyday question about your child. **[Lees dit in het Nederlands → OUDERS.md](OUDERS.md)**
- **[For people who build learning apps](#for-people-who-build-learning-apps)**: have an exercise or a screen checked against rules with a source.

## For parents

### What is it?

A small package of checked information that you add to Claude, an AI assistant you chat with. Such a package is called a "skill". This one is called `ask-about-my-child`. After that you ask your question in your own words, and Claude looks up the answer in the package. You get a short answer in plain language, with how sure it is, who you can talk to when that applies, and where to read more.

### What can you ask?

| Subject | For example |
|---|---|
| Sleep and screens | "My son of 5 will not go to sleep. What can I do?" |
| Feelings and hard times | "How do I help my child after our divorce?" |
| Behaviour and attention | "My toddler has a tantrum every day. How do I react?" |
| Motivation and practice | "Do reward stickers help or harm?" |
| Friends and school | "Is it a good idea to repeat a year?" |
| Learning fast | "My child is bored in class. Can I ask for harder work?" |
| Speech and language | "My child has started to stutter. What do I do?" |
| Reading and spelling | "My son of 7 mixes up b and d. Is that dyslexia?" |
| Numbers and maths | "How do we practise the tables?" |
| Hands and daily skills | "Can my child start school without being potty trained?" |
| Moving and play | "How does my child learn to ride a bike?" |
| Ready for school | "Does my child need to know letters before first grade?" |
| What a child learns in each class | "What does my daughter learn in third grade?" |

You can ask that last question for every class, from kindergarten to sixth grade. The goals are what the school works towards, not a test for your child. Schools do not all plan the same step in the same year, so your school may do it earlier or later.

### What it will not do

- **No diagnosis.** It cannot tell whether your child has dyslexia, ADHD or autism, or is gifted. It can tell you who examines that.
- **No medicine doses.** Ask the pharmacist or the doctor.
- **No emergency service.** Is someone in danger, for example a child who has trouble breathing? In Belgium, call **112** now. Elsewhere, call your local emergency number. Do not type a question first.

If you are worried about your child, you can always go to a doctor, the school or, in Flanders, the CLB. You do not need an answer from here first.

### How to use it

You need a Claude account. A free one works too.

1. **Download [ask-about-my-child.zip](https://github.com/put-it-online/child-expert-skills/raw/main/downloads/ask-about-my-child.zip).** Do not unzip it. On a Mac, Safari may unzip it by itself. If so, turn off "Open 'safe' files after downloading" in Safari's settings, under General, and download it again.
2. **Sign in at [claude.ai](https://claude.ai).** Go to Settings > Capabilities and switch on "Code execution and file creation". In the newer layout it is called "Create and edit files".
3. **Go to [claude.ai/plugins](https://claude.ai/plugins).** Click "Add", choose "Upload plugin" and pick the ZIP file. In the older layout: Customize > Skills > "+" > "Create skill" > "Upload a skill".
4. **Start a new chat** and begin your question with "Use ask-about-my-child". For example: "Use ask-about-my-child. My son is 5 and will not go to sleep. What can I do?" Give the age, and the school year if it matters.

Menus can change. If yours look different, see [Claude's help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude). Each person adds the package to their own account, so your partner does this too.

**ChatGPT or another assistant?** ChatGPT's [help page](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) names only Business, Enterprise, Healthcare and Edu for skills. We have not tested this package there, or anywhere else outside Claude.

**Already using Claude Code?** The [plugin install](#claude-code) below brings this skill too.

### An example

A question from our tests, about a made-up child: "My son of 5 will not sleep in the evening, we spend an hour on it every night. What can I do?" This is part of the answer, translated from Dutch. "[...]" marks what we left out.

> An hour, every evening: that is tiring. There is something you can try yourself, and you may also ask for help right now.
>
> - **Fixed, calm steps.** Choose a few that suit you and do them in the same order every evening. [...]
> - **Look at the nap.** Does he still nap during the day? That often goes together with falling asleep later. There is no fixed age to stop. [...]
>
> How sure is this? There are only a few or small studies on this, so see it as something to try. The research on fixed steps was mostly about younger children.
>
> **Who to talk to?** If he keeps resisting, calling out or waking up, you can go to the family doctor, the paediatrician or the CLB (free, you can contact them yourself). You do not have to wait a while first.
>
> [...]

The CLB is the Flemish service that supports pupils and their parents.

### Good to know first

- **It was made by AI.** No doctor, teacher or therapist has reviewed it as a whole. It does not replace one.
- **The evidence is often modest.** The answer should say so.
- **It is written for Flanders**, the Dutch-speaking part of Belgium. School years, services and phone numbers can differ where you live.
- **Claude can make mistakes**, also with this package. It may not always use the package by itself. That is why you start with "Use ask-about-my-child".
- **Leave out names, the school and the birth date.** The age and the school year are enough. What you type goes to the company behind the AI; for Claude that is Anthropic.

## For people who build learning apps

Ten of the eleven skills here advise people who build learning apps and exercises for children aged 2 to 12. They follow the open [Agent Skills](https://agentskills.io) format, so they are not tied to one tool. We made and tested them with [Claude Code](https://code.claude.com).

These ten judge a design or a finished screen against rules that each name their source, how strong the evidence is, and which ages it covers.

They were made for one private learning app for a Flemish family. We share them because the research took a lot of work and others may be able to use it.

**Read this first.** All the skills here were researched and written by AI agents (Claude), directed by a software developer, not by an educator. No teacher, therapist or researcher has reviewed them as a whole. The ten give advice for a design. None of the skills diagnoses a child or replaces a professional.

### The skills

| Skill | Advises on | Rules and goals | Sources |
|---|---|---|---|
| [`how-children-learn`](skills/how-children-learn/SKILL.md) | how to build an exercise for ages 2 to 7 | 209 | 272 |
| [`how-pupils-learn`](skills/how-pupils-learn/SKILL.md) | how to build an exercise for ages 6 to 12 | 403 | 711 |
| [`ready-for-first-grade`](skills/ready-for-first-grade/SKILL.md) | what to train in kindergarten, and in which order | 169 | 99 |
| [`ready-for-secondary-school`](skills/ready-for-secondary-school/SKILL.md) | what to train in primary school, and in which order | 616 | 287 |
| [`speech-therapist`](skills/speech-therapist/SKILL.md) | speech sounds, language, stuttering, voice | 240 | 458 |
| [`occupational-therapist`](skills/occupational-therapist/SKILL.md) | hands, handwriting, self-care, the senses | 247 | 558 |
| [`psychomotor-therapist`](skills/psychomotor-therapist/SKILL.md) | moving with the whole body | 264 | 621 |
| [`remedial-educator`](skills/remedial-educator/SKILL.md) | reading, spelling and maths when it goes hard | 270 | 553 |
| [`developmental-psychologist`](skills/developmental-psychologist/SKILL.md) | feelings, attention, motivation, behaviour | 283 | 631 |
| [`giftedness-specialist`](skills/giftedness-specialist/SKILL.md) | children who learn faster than what is offered | 257 | 516 |

Together these ten hold 2,958 rules and goals. The source lists overlap: one study can stand in several of them.

Use `how-children-learn` with `ready-for-first-grade` for kindergarten, and `how-pupils-learn` with `ready-for-secondary-school` for primary school. Add a specialist when the exercise touches that field.

The eleventh skill, [`ask-about-my-child`](skills/ask-about-my-child/SKILL.md), answers parents and does not review designs. It holds no research of its own: see [how the parent skill was made](#how-the-parent-skill-was-made).

### Install

#### Claude Code

```
claude plugin marketplace add put-it-online/child-expert-skills
claude plugin install child-expert-skills@child-expert-skills
```

#### Other agents

Clone the whole repository and point your agent to the folders in `skills/`:

```
git clone https://github.com/put-it-online/child-expert-skills.git
```

- **Keep the folders together.** Skills refer to each other. If you copy a single skill folder, the skills it refers to are missing. Only `ask-about-my-child` is made to work alone. The list of notes about a child that cannot wait does come along: each skill that uses it has its own copy, `urgent-notes.md`.
- **`${CLAUDE_SKILL_DIR}`** in the files means the folder of the skill itself. Claude Code fills it in. If your agent does not, tell it which folder that is.

#### Use

Ask, for example:

> Review this exercise with how-children-learn and ready-for-first-grade: a child in the last year of kindergarten (5 years and 4 months), who knows the letters s, m and k and no other goals yet, hears a word and taps the letter it starts with. After a wrong tap the screen shows a red cross and the next word.

Always give the age, the school year and what the child already knows. Without them the `ready-for-*` skills ask for them first.

You get the warnings first, then a verdict per rule (met, not met or unclear) with the reason, the grade of the evidence and concrete advice.

The skills are Markdown files, so you can also read them without an agent.

### Where the knowledge comes from

#### What counts as a source

- Peer-reviewed studies, with meta-analyses and systematic reviews first.
- Official texts: the Flemish minimum goals, the curricula of the Flemish school networks, legislation.
- Guidelines of professional bodies.
- Commercial sources (publishers, platform rules) are labelled as such, and their evidence is never graded above "limited".

A statement without a source does not count. Every source stands in the `sources.md` of its skill, with its type, the age and language of the children studied, and whether we read the full text or only the abstract.

#### How the research was done

1. **Search.** Each topic went to its own research agent, with a written brief. For the specialists we went deeper: 162 agents, each on one profession, one topic and, for most topics, one age group. They had to say where the evidence is thin or missing.
2. **Claims.** Findings were cut into single claims: one statement, one source, the place in that source.
3. **Refutation.** Other agents, who had not written the claims, opened the source themselves and tried to refute each claim. They had to quote the passage and check that the children studied match the ages the claim names. Checking from memory was not allowed.
4. **The strictest verdict won.** From the third round on, two agents checked every claim independently. When they disagreed, the stricter verdict counted.
5. **Rules.** Rules were written from confirmed claims. In the later rounds, fresh agents then compared the rules with the claims and corrected them.
6. **Tests.** Each of the ten skills ran on fictional cases with an answer key, by an agent that could not see the key. A script checks the form of every rule and source.

#### How the parent skill was made

`ask-about-my-child` has two parts, both rewritten in plain words for parents.

**The answers to everyday questions** are a selection from the ten skills. Each entry names the rules it comes from. A second agent, which had not written the entry, compared it with those rules and corrected it where it said too much or left out a limit. That check was against our rules, not against the original studies again.

**The school goals by class** are not a selection: all 163 goals of `ready-for-first-grade` and all 609 goals of `ready-for-secondary-school` are included. A second agent compared every line with the goal it comes from.

A script, `skills/ask-about-my-child/scripts/check_topics.py`, guards the links with the other skills. It reports an error when a school goal is missing. It also reports an error when an entry cites a rule or source that does not exist, covers ages its rules do not cover, or claims stronger evidence than its weakest rule. It cannot judge whether the wording is right.

The skill was also tried on fictional questions from parents and children.

#### What the checking removed

| Round                            | Claims checked | Confirmed in every check | How they were checked |
| -------------------------------- | -------------- | ------------------------ | --------------------- |
| How children learn, first round  | 193            | 175                      | once, a sample twice  |
| How children learn, first sounds | 70             | 66                       | once, a sample twice  |
| Ready for first grade            | 238            | 200                      | once, a sample twice  |
| Kindergarten, youngest years     | 460            | 398                      | all twice             |
| Primary school, grades 1 and 2   | 1,063          | 884                      | all twice             |
| Primary school, grades 3 and 4   | 1,079          | 918                      | all twice             |
| Primary school, grades 5 and 6   | 1,114          | 998                      | all twice             |
| Specialists, broad round         | 1,590          | 1,284                    | all twice             |
| Specialists, deep round          | 5,986          | 5,274                    | all twice             |
| **Total**                        | **11,793**     | **10,197**               |                       |

So about one claim in seven did not pass every check. Such a claim was dropped, or reworded or split and checked again. Not every confirmed claim became a rule: many are background.

### How strong is the evidence?

Mostly modest, and the ten skills say so for each rule:

| Grade     | Meaning                                                | Number        |
| --------- | ------------------------------------------------------ | ------------- |
| strong    | consistent meta-analyses that cover the age            | 5    |
| moderate  | a meta-analysis, or consistent studies with a caveat   | 115  |
| limited   | one or a few small studies, or evidence from elsewhere | 1,507   |
| consensus | guidance or expert agreement, not tested directly      | 538 |

Some rules carry no grade: goals taken from an official text or curriculum, and the owner's own decisions.

A rule marked `extrapolated` rests on children of another age or another language. Read a rule as well-founded advice, rarely as proof.

### Known limits

- **AI made this.** The checks catch many errors, not all. The checking agents are also Claude, so they can share a blind spot. Open the source before you rest an important decision on a rule.
- **Many studies are behind a paywall.** Of the 4,706 source entries, 1,915 were read in full text. Most of the others were read as an abstract only.
- **Flemish research is scarce.** Much evidence comes from English-speaking children.
- **Flanders is the frame.** The goals, school years, care routes and parent texts are Flemish. Outside Flanders, use the `how-*` skills first.
- **Rules go out of date.** The research ran from October to December 2026. Check legislation, reimbursement and curricula again. The script of the two `ready-for-*` skills fails on purpose once an official source was last checked more than 180 days ago.
- **The skills were tested on fictional cases**, not in a study with children.

### Facts and choices

Rules that start with `WIM-` are no evidence. They are choices of the owner of the original app, such as no advertising, no rewards that lure a child back, and a child in tears means the design failed. They are marked `decision: owner`, and the research for and against stands next to them. Replace them with your own.

"The owner" in the files is the person who decides about the app: in your project, that is you. Dutch names such as Rondelengte or Antwoorden kiezen point to decisions of the original project.

### Signals about a child

The six specialist skills can also read dated notes about a child and say when a pattern is worth discussing with a professional. They do so only when a source says both how long such a pattern should last and how often it is a false alarm. A signal is never a diagnosis. If you are worried about a child, do not wait for a signal: talk to a doctor, the school or, in Flanders, the CLB.

## Found a mistake?

Please open an [issue](https://github.com/put-it-online/child-expert-skills/issues) that says what is wrong, with the rule ID (such as `MEM-07`) and a source if you have them. A parent can simply describe the question and the answer. Pull requests are fine too. Corrections from teachers, therapists and researchers are very welcome. Never post information about a real child.

## Licence

The texts are under [CC BY-SA 4.0](LICENSE): use and adapt them, also commercially, with credit and under the same licence. The Python scripts are under the [MIT licence](LICENSE-CODE). The cited sources belong to their authors.
