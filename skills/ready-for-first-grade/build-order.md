# Build order

One numbered entry per goal or group: `<n>. <GOAL-ID or group:name> | <reason> | <source IDs>`. Plan mode proposes the first candidates in this order (see SKILL.md); a known goal is never proposed again.

## Contents

- How the order is decided
- The letter-sounds group
- Fallbacks for missing facts
- Order

## How the order is decided

- **School-year stage.** A goal's stage is its earliest school year: K0, then K1, then K2 (together Leer Lokaal fase 1), then K3 and G1 together (fase 2). A group takes the stage of its earliest member. A school year is when a goal is offered, never a deadline (G032).
- **Prerequisites.** A goal never comes before its prerequisites.
- **Official signal.** Within a stage: goals to reach at population level, which the kindergarten survey tests and the screening from 2027-28 covers (language of instruction, number sense), come first; then the sound-awareness goals, which are planned to join the screening (G010); then the other pursued and app-chosen goals.
- **Evidence.** Within the same signal: `predicts` strong, then moderate, then weak; among equal `predicts`, `trainable` lasting, then short-term, then unknown; then official code order.
- **Unknown evidence.** A goal with `predicts: unknown` is not ranked by evidence: it sits right after its prerequisites, or, without one in the same tier, in official code order at the end of its tier. Its entry says so.
- **No official code.** K0-K2 goals are never official, so in place of code order they follow domain order: oral language and numeracy (the domains to reach and screened), then early literacy, fine motor, attention and social-emotional, then goal ID.

One placement follows another rule, and says so: inside sound awareness, larger units and recognising come first because `how-children-learn` owns the order of a teaching sequence (LIT-03). The letter group sits in stage K2, before the sound-awareness goals, so letters are never held back until sound awareness is complete (MYTH-09).

## The letter-sounds group

`group:letter-sounds` holds the two letter-sound links (ELT-11 points to the letter for a sound, ELT-10 names the sound of a letter). Each letter is practised through them, and the group has one fixed place below, in stage K2, the stage of its earliest member. Which letter comes next is decided per child at run time, in three levels:

- Letters already taught in class follow the class.
- Letters taught ahead of the class follow the known sequence of the class's reading method; one writing method, Ik pen 2024, follows the letter order of the reading method Veilig leren lezen Zoem-versie (G045). Methods are commercial and differ: for example one method starts from a few key words and the letters taken from them (G007), another lists its own kindergarten letter sets (G049).
- Only when neither class letters nor a method letter order are known does the research order decide: within the sound classes and their order in LIT-14 (and a fixed order per LIT-04, both in `how-children-learn`), the skill uses its own letter sequence, a choice made within that how-children-learn rule and not tested: **l, r, a, m, n, o, j, w, i, s, f, e, g, h, u, v, z, d, k, p, t, b**. Tie-breaks: s first among the obstruents, the plosives after the other obstruents and b last among the plosives follow LIT-14; everything else within a class is alphabetical, the skill's own choice. The vowels and their order a, o, i, e, u are also the skill's own choice: one short vowel after every two consonants, so that words of known letters (`ready-for-secondary-school:RDG-05`) can come early. Leerpunt only refines which letters are offered within that order: letters that come early in first grade are the better choice, and c, q, y and x are best left out in kindergarten, with an exception for c when it is in the child's own name (G025, guidance); they follow after b, in the order c, q, x, y, from G1 (c already in kindergarten when it is in the child's name). Two-sign vowels and long vowels are outside LIT-14's classes and this order; without a class or method they are a gap, reported as such.

In Plan the group takes one of the at most three places: it names the next letter in the per-child order whose sound is not known, with ELT-11 and ELT-10. A letter listed as known covers ELT-10 and ELT-11 for that letter; it is never proposed again or moved back, also when the class taught it outside the research order. Writing a letter and reading or writing words of known letters are first-grade goals of `ready-for-secondary-school` (`ready-for-secondary-school:WRT-01`, `ready-for-secondary-school:RDG-05`, `ready-for-secondary-school:WRT-04`); a K3 child may run ahead into them (SKILL.md, Plan step 1). GO! places a child's personally important letters first, then about fifteen letters, then all letters (G017, another network's placement, not a norm). Inside one letter, recognising comes before naming (LIT-03).

## Fallbacks for missing facts

SKILL.md names the facts each mode asks for. Any other missing fact gets a fallback, not a question: no curriculum or method → the build order as written and the research letter order above; no method letter order → the research order for letters ahead of the class; no letters seen in class → the method letter order or the research order; no letter shape → named as open for WIM-08 in `how-children-learn`, not judged here; speech therapy not stated → no therapy; no age → not needed, the school year decides.

## Order

1. NUM-30 | stage K0 (Leer Lokaal fase 1); counting fluency predicts maths at the end of preschool (moderate) | G032, G018, G012
2. NUM-33 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite NUM-30 | G032, G079
3. NUM-37 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite NUM-30 | G032, G018, G079, G088
4. NUM-39 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite NUM-30 | G032, G089, G087
5. NUM-32 | stage K0 (Leer Lokaal fase 1); small exact sets are named before the counting principles (an order of acquisition, not a tested teaching order); cardinal value predicts (moderate) | G032, G023, G012
6. NUM-34 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite NUM-30, NUM-32 | G032, G079, G018
7. ELT-30 | stage K0 (Leer Lokaal fase 1); knowing nursery rhymes predicts later rhyme and phoneme sensitivity and reading (moderate) | G032, G091, G080, G017
8. ORL-13 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080, G065
9. ORL-14 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080, G065
10. ORL-18 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G075, G076, G083
11. ORL-26 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-18 | G032, G074, G080
12. ORL-27 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-18 | G032, G067, G080
13. ORL-28 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-27 | G032, G080
14. ORL-29 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-27 | G032, G080
15. ORL-37 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-18 | G032, G080
16. ORL-39 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-18 | G032, G084, G080
17. ORL-12 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-18; short-term trainable | G032, G075, G065, G008
18. ORL-19 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080, G076
19. ORL-40 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-19 | G032, G080, G076
20. ORL-20 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080
21. ORL-21 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G074, G077
22. ORL-23 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-21 | G032, G076
23. ORL-31 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-21 | G032, G078
24. ELT-41 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-21 | G032, G080
25. ORL-24 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G074, G080, G065
26. ORL-25 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ORL-24 | G032, G067, G074, G065
27. ORL-30 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G079, G080
28. NUM-35 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G018, G079
29. NUM-36 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite NUM-35 | G032, G018, G079
30. NUM-43 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G082
31. NUM-44 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G084
32. NUM-46 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G085
33. NUM-48 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080
34. ELT-31 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code); lasting trainable | G032, G017, G093
35. ELT-32 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G017
36. ELT-33 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080
37. FMS-11 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G065
38. FMS-16 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G066
39. FMS-17 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite FMS-16 | G032, G066
40. FMS-18 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite FMS-16 | G032, G067, G066, G071
41. ELT-34 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite FMS-16 | G032, G092
42. FMS-13 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite FMS-18 | G032, G065, G066
43. FMS-19 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G070
44. FMS-25 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite FMS-19 | G032, G070
45. FMS-20 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G071
46. FMS-22 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite FMS-20 | G032, G069, G073, G071
47. FMS-21 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G072, G071
48. FMS-23 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G065
49. ATT-08 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G098, G080
50. ATT-09 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ATT-08 | G032, G080
51. ATT-10 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ATT-08 | G032, G080
52. ATT-13 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ATT-08 | G032, G067
53. ATT-11 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080
54. ATT-12 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ATT-11 | G032, G080
55. ATT-15 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ATT-11 | G032, G079, G097
56. SEW-07 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G097, G080, G079
57. SEW-08 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite SEW-07 | G032, G099
58. SEW-10 | stage K0 (Leer Lokaal fase 1); predicts unknown: after its prerequisite SEW-07 | G032, G096
59. SEW-11 | stage K0 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G080
60. ORL-22 | stage K1 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G077, G076
61. ORL-32 | stage K1 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G065
62. NUM-40 | stage K1 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G086
63. FMS-12 | stage K1 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G065
64. group:letter-sounds | stage K2 (Leer Lokaal fase 1), the stage of its earliest member (ELT-11, K2): letters are linked to sounds certainly from K2, together with sound awareness and not held back until it is complete; letter knowledge is the strongest kindergarten predictor of early reading; the next letter is chosen per child (see above) | G032, G013, G044, G014, G028, G039, G007, G049, G025, G017
65. FMS-10 | stage K2 (Leer Lokaal fase 1); copying shapes is the most consistent fine-motor predictor of early reading (moderate) | G032, G003
66. ORL-33 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G065
67. ORL-34 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G065
68. ORL-35 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G074
69. ORL-36 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G067
70. ORL-38 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G081
71. NUM-31 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G018
72. NUM-38 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G018
73. NUM-41 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G079, G018
74. NUM-50 | stage K2 (Leer Lokaal fase 1); predicts unknown: after its prerequisite NUM-41 | G032, G079, G018
75. NUM-42 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G018
76. NUM-45 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G084
77. NUM-47 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G084
78. NUM-49 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G018
79. ELT-35 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G066
80. ELT-37 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G017
81. ELT-36 | stage K2 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ELT-37 | G032, G090
82. ELT-38 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G017, G081
83. ELT-39 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G017
84. ELT-40 | stage K2 (Leer Lokaal fase 1); predicts unknown: after its prerequisite ELT-39; short-term trainable | G032, G017, G094
85. FMS-24 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G068
86. ATT-14 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G095
87. SEW-09 | stage K2 (Leer Lokaal fase 1); predicts unknown: at the end of its tier, in domain order (no official code) | G032, G097, G081, G079
88. NUM-08 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; symbolic number ability predicts (moderate); board games gave lasting gains | G052, G054, G053, G022, G035
89. ORL-05 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; language comprehension predicts reading comprehension (moderate); short-term trainable | G052, G054, G053, G016, G019, G008
90. ORL-06 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
91. ORL-07 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
92. ORL-15 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
93. ORL-08 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
94. ORL-16 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
95. ORL-17 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
96. ORL-09 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-05 | G052, G054, G053, G016, G019, G008
97. ORL-01 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; predicts as ORL-05 (moderate); trainability unknown; official order 1.3.2 | G052, G054, G053, G016, G019
98. ORL-02 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-01 | G052, G054, G053, G016, G019
99. ORL-03 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-01, extrapolated; official order 1.3.3 | G052, G054, G053, G016, G019
100. ORL-04 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; as ORL-01, extrapolated; official order 1.3.4 | G052, G054, G053, G016, G019
101. NUM-01 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; the counting-and-comparison combination predicts (moderate); trainability unknown; official order 2.1.1 | G052, G054, G053, G040
102. NUM-02 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; predicts unknown, but placed right before NUM-03 rather than at the end of its tier because it is NUM-03's prerequisite; official order 2.1.4 | G052, G054, G053, G061
103. NUM-03 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; early number competence, which includes counting, predicts first-grade arithmetic (moderate); official order 2.1.8 | G052, G054, G053, G020
104. NUM-10 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; right after its prerequisite NUM-03; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
105. NUM-11 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; after its prerequisites NUM-03 and NUM-08, following NUM-10, which also sits right after NUM-03; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
106. NUM-04 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; comparison predicts arithmetic (moderate); official order 2.1.8 | G052, G054, G053, G006
107. NUM-12 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; right after its prerequisite NUM-04; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
108. NUM-06 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; advanced counting predicts more than basic counting (moderate); official order 2.1.10 | G052, G054, G053, G029
109. NUM-18 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; as NUM-06 (moderate) | G052, G054, G053, G029
110. NUM-07 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; after its prerequisites NUM-03 and NUM-06, following NUM-18, which shares NUM-06's evidence rank; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
111. NUM-19 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; after its prerequisites NUM-03 and NUM-18, following NUM-07; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
112. ATT-01 | to reach at population level, tested in the kindergarten survey, language screened from 2027-28; listening and vocabulary are the to-reach base for first grade; official order 1.3.1; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G016, G059
113. NUM-05 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; official order 2.1.9; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
114. NUM-09 | to reach at population level, tested in the kindergarten survey, number sense screened from 2027-28; official order 2.1.11; predicts unknown: placed by prerequisites and official order | G052, G054, G053, G061
115. ELT-03 | pursued; sound awareness is planned to join the screening (G010); larger units first, following LIT-03; a stepping stone, not a gate | G010, G058, G046
116. ELT-01 | pursued; sound awareness is planned to join the screening (G010); rhyme as a larger unit, following LIT-03; phonological sensitivity predicts (moderate) | G010, G058, G001, G005
117. ELT-04 | pursued; sound awareness is planned to join the screening (G010); the first single-sound goal; phonological awareness predicts later decoding (moderate) | G010, G058, G028, G004, G005
118. ELT-02 | pursued; sound awareness is planned to join the screening (G010); after ELT-01, recognising before producing (LIT-03); predicts (moderate) | G010, G058, G005
119. ELT-05 | pursued; sound awareness is planned to join the screening (G010); after ELT-04; predicts as ELT-04 (moderate) | G010, G058, G028
120. ELT-09 | pursued; sound awareness is planned to join the screening (G010); after ELT-04; predicts as ELT-04 (moderate) | G010, G058, G028
121. ELT-06 | pursued; sound awareness is planned to join the screening (G010); after ELT-04 (LIT-03); first-sound identification predicts (moderate) | G010, G005
122. NUM-17 | pursued or app-chosen, after the to-reach and screened goals; patterning at age 4 predicts later maths (moderate) | G060, G036
123. NUM-13 | pursued or app-chosen, after the to-reach and screened goals; after NUM-08; digit comparison predicts calculation (moderate) | G006
124. FMS-03 | pursued or app-chosen, after the to-reach and screened goals; a prewriting task predicts first-grade handwriting quality (moderate); short-term trainable | G058, G047, G042, G024
125. FMS-14 | pursued or app-chosen, after the to-reach and screened goals; as FMS-03 | G058, G047, G042, G024
126. FMS-04 | pursued or app-chosen, after the to-reach and screened goals; as FMS-03 | G058, G047, G042, G024
127. ELT-20 | pursued or app-chosen, after the to-reach and screened goals; print concepts predict decoding (weak); short-term trainable | G058, G028
128. ELT-26 | pursued or app-chosen, after the to-reach and screened goals; as ELT-20 | G058, G028
129. ELT-21 | pursued or app-chosen, after the to-reach and screened goals; as ELT-20 | G058, G028
130. ORL-10 | pursued or app-chosen, after the to-reach and screened goals; official order 1.1.9; predicts unknown: placed by prerequisites and official order | G058
131. ELT-22 | pursued or app-chosen, after the to-reach and screened goals; official order 1.1.11; predicts unknown: placed by prerequisites and official order | G058
132. FMS-01 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.1, after FMS-12; predicts unknown: placed by prerequisites and official order | G058
133. FMS-02 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.2; predicts unknown: placed by prerequisites and official order | G058
134. FMS-05 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.5; predicts unknown: placed by prerequisites and official order | G058
135. FMS-06 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.6; predicts unknown: placed by prerequisites and official order | G058
136. FMS-07 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.7; predicts unknown: placed by prerequisites and official order | G058
137. ELT-25 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.8; predicts unknown: placed by prerequisites and official order | G058
138. ELT-24 | pursued or app-chosen, after the to-reach and screened goals; official order 1.2.9; predicts unknown: placed by prerequisites and official order | G058
139. ORL-11 | pursued or app-chosen, after the to-reach and screened goals; official order 1.3.7; predicts unknown: placed by prerequisites and official order | G058
140. ELT-08 | pursued or app-chosen, after the to-reach and screened goals; official order 1.4.4; predicts unknown: placed by prerequisites and official order | G058
141. ELT-15 | pursued or app-chosen, after the to-reach and screened goals; official order 1.4.4; predicts unknown: placed by prerequisites and official order | G058
142. ELT-07 | pursued or app-chosen, after the to-reach and screened goals; official order 1.4.5; predicts unknown: placed by prerequisites and official order | G058
143. ELT-23 | pursued or app-chosen, after the to-reach and screened goals; official order 1.5.1; predicts unknown: placed by prerequisites and official order | G058
144. ELT-28 | pursued or app-chosen, after the to-reach and screened goals; official order 1.5.1; predicts unknown: placed by prerequisites and official order | G058
145. NUM-14 | pursued or app-chosen, after the to-reach and screened goals; official order 2.2.2, after NUM-03; predicts unknown: placed by prerequisites and official order | G060
146. NUM-15 | pursued or app-chosen, after the to-reach and screened goals; official order 2.2.2, after NUM-03; predicts unknown: placed by prerequisites and official order | G060
147. NUM-16 | pursued or app-chosen, after the to-reach and screened goals; official order 2.2.2, after NUM-03; predicts unknown: placed by prerequisites and official order | G060
148. FMS-09 | pursued or app-chosen, after the to-reach and screened goals; official order 7.1.9, official from 2027-28; predicts unknown: placed by prerequisites and official order | G057, G032
149. SEW-01 | pursued or app-chosen, after the to-reach and screened goals; official order 7.2.1, official from 2027-28; predicts unknown: placed by prerequisites and official order | G057, G032
150. FMS-08 | pursued or app-chosen, after the to-reach and screened goals; old developmental goal 1.30, valid until 2027-08-31; predicts unknown: placed by prerequisites and official order | G055
151. FMS-15 | pursued or app-chosen, after the to-reach and screened goals; old developmental goal 1.30, valid until 2027-08-31; predicts unknown: placed by prerequisites and official order | G055
152. ATT-02 | pursued or app-chosen, after the to-reach and screened goals; official order 9.2.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
153. ATT-03 | pursued or app-chosen, after the to-reach and screened goals; official order 9.2.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
154. ATT-04 | pursued or app-chosen, after the to-reach and screened goals; official order 9.2.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
155. ATT-07 | pursued or app-chosen, after the to-reach and screened goals; official order 9.2.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
156. SEW-02 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.1, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
157. SEW-03 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.1, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
158. ATT-05 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
159. SEW-04 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
160. SEW-05 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
161. SEW-06 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.3, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
162. ATT-06 | pursued or app-chosen, after the to-reach and screened goals; official order 9.3.5, official from 2027-28; predicts unknown: placed by prerequisites and official order | G056, G032
