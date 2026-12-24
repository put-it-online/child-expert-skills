# Build order

One numbered entry per goal or group: `<n>. <GOAL-ID or group:name> | <reason> | <source IDs>`. Plan mode proposes the first candidates in this order (see SKILL.md); a known goal is never proposed again.

## Contents

- How the order is decided
- Kindergarten goals at the start of G1
- Letters in G1
- Fallbacks for missing facts
- Order

## How the order is decided

- **School-year stage.** A goal's stage is its earliest school year: G1, then G2, G3, G4, G5 and G6 (a goal with G2, G3 starts in G2). A school year is when a goal is offered, never a deadline (G106, G066).
- **Prerequisites.** A goal never comes before its prerequisites in this skill. A skill-qualified prerequisite (`ready-for-first-grade:<ID>`) is not in this list: when it is not known, Plan offers it first (SKILL.md, Plan step 4).
- **Official signal.** No official goal sits in G1 or G2 (G066, G030), so the signal is the decree's own weight: at least half the lesson time goes to Dutch and maths (G066). Within a stage, Dutch reading, maths number, Dutch writing, Dutch oral language and maths measure and space come first, in that order; then world, learning to learn, social-emotional, digital media, arts, physical and French. A goal that a later wave adds to an earlier, already ordered stage (such as PHY-37 in G3 and NUM-53 in G4) comes at the head of that wave's entries, so the entries of earlier waves keep their numbers. In G3 and G4 the official goals are set for the end of G4 in every domain but French; the order keeps the decree's weight, Dutch and maths first (G066), and a fourth-year goal starts in G3 only where a curriculum places it there, because no official goal exists for G3 (G030). In G5 and G6 the official goals are set for the end of G6, for Dutch and maths at individual level and for the other domains at population level, and they bind per certificate cohort only from 2028-29 (Dutch, maths, science and technology) or 2030-31 (the rest, French included) (G066, G030); the order keeps the decree's weight, Dutch and maths first (G066), and a sixth-year goal starts in G5 only where a curriculum places it there, because no official goal exists for G5 (G030).
- **Evidence.** Within the same domain group: `predicts` strong, then moderate, then weak; among equal `predicts`, `trainable` lasting, then short-term, then unknown.
- **Unknown evidence and ties.** A goal with `predicts: unknown` is ranked only by `trainable` (lasting, then short-term, then unknown): it sits right after its prerequisites, or, without one, at the end of its tier. Ties are broken by the goal's number within its domain in G1 and G2, and from G3 by its rank among the goals of its domain in the same stage, because the third- and fourth-year goals continue each domain's numbering (each file numbers its goals in curriculum order), then by domain order, so the domains of a tier alternate and Plan's three places do not fill with one domain (Claude's call, not tested). Each entry says which rule placed it.

The order is a default for the app's offer, not a teaching sequence the class follows. Learning-to-learn goals are practised inside reading, spelling and maths exercises, never instead of them (G096, G097, G098).

## Kindergarten goals at the start of G1

For a G1 pupil, the `ready-for-first-grade` goals with `G1` in their `school-year` that are not known come before every entry below, in that skill's build-order position, cited skill-qualified (SKILL.md, Plan step 3). They describe what a child brings into first grade: OVSG lets compulsory-age kindergartners who did not sufficiently reach the goals of its second phase keep practising them in G1 (G033, G105), and the letter-sound line runs from K3 through G1 towards the fourth year (G001). They are "next", never "missing".

## Letters in G1

RDG-01, RDG-02, WRT-01 and the word goals that use letters (RDG-04, RDG-05, WRT-04) are offered per letter. Which letter comes next follows the class: letters taught in class follow the class; letters ahead of it follow the reading method's letter order when the child facts give it; otherwise the research letter order of `ready-for-first-grade`'s build order. Reading methods spread the letters over the whole of G1 (one method in eight four-week anchors, G113) and differ in their order (G114, G115), so a method order is labelled commercial. A word is offered only when every letter in it is known, and a new letter is read in words at once together with known letters (G010, professional guidance). Reading and spelling the same words go together (G009).

## Fallbacks for missing facts

SKILL.md names the facts each mode asks for. Any other missing fact gets a fallback, not a question: no curriculum or method → the build order as written; no reading method or method letter order → the class letters, then the research letter order; no maths method → the build order as written; no letters seen in class → the research letter order; no handwriting script → joined script, the standard Op.stap and OVSG teach (G003, G007); speech therapy not stated → no therapy; no age → not needed, the school year decides.

## Order

1. RDG-01 | stage G1; Dutch and maths first; predicts moderate; short-term trainable | G003, G004, G005, G066
2. RDG-04 | stage G1; Dutch and maths first; predicts strong | G003, G004, G008, G066
3. RDG-06 | stage G1; Dutch and maths first; predicts strong | G003, G004, G008, G066
4. RDG-02 | stage G1; Dutch and maths first; predicts moderate; short-term trainable | G004, G003, G005, G066
5. RDG-05 | stage G1; Dutch and maths first; predicts strong | G003, G116, G008, G066
6. RDG-07 | stage G1; Dutch and maths first; predicts strong | G003, G012, G008, G066
7. ORA-01 | stage G1; Dutch and maths first; predicts moderate | G031, G003, G008, G066
8. ORA-15 | stage G1; Dutch and maths first; predicts moderate | G012, G009, G008, G066
9. ORA-18 | stage G1; Dutch and maths first; predicts unknown: lasting trainable first, then by goal number | G032, G034, G066
10. WRT-02 | stage G1; Dutch and maths first; predicts unknown: short-term trainable first, then by goal number | G003, G022, G066
11. WRT-12 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-02 | G018, G028, G066
12. NUM-01 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G041, G066
13. WRT-01 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G009, G116, G066
14. MSP-01 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G054, G003, G066
15. NUM-02 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G041, G066
16. ORA-02 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite ORA-01 | G031, G036, G066
17. MSP-02 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite MSP-01 | G003, G054, G066
18. RDG-03 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-01 | G004, G066
19. NUM-03 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G041, G066
20. NUM-06 | stage G1; Dutch and maths first; predicts moderate | G003, G041, G044, G066
21. ORA-03 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G012, G066
22. MSP-03 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite MSP-01 | G060, G066
23. NUM-04 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-03 | G003, G041, G066
24. WRT-04 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-01 | G018, G003, G066
25. ORA-04 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite ORA-01 | G012, G066
26. NUM-05 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G041, G003, G066
27. WRT-05 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-04 | G022, G018, G066
28. ORA-05 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G012, G066
29. MSP-05 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G062, G066
30. WRT-06 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-04 | G022, G025, G066
31. ORA-06 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite ORA-01 | G012, G066
32. MSP-06 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite MSP-05 | G003, G054, G066
33. NUM-07 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G040, G066
34. WRT-07 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-04, RDG-01 | G003, G022, G066
35. ORA-07 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G031, G066
36. NUM-08 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-07 | G040, G043, G066
37. NUM-12 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-08 | G042, G039, G066
38. MSP-08 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G054, G066
39. RDG-09 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-04 | G004, G066
40. NUM-09 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-04, NUM-07 | G003, G041, G066
41. WRT-09 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-04 | G022, G066
42. ORA-09 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G031, G066
43. MSP-09 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-03 | G003, G054, G066
44. NUM-10 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-08, NUM-09 | G003, G040, G066
45. WRT-10 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-04 | G012, G066
46. ORA-10 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite ORA-09 | G031, G066
47. MSP-10 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite MSP-09, NUM-10 | G003, G054, G066
48. NUM-11 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-08 | G003, G039, G066
49. WRT-11 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite WRT-02 | G012, G066
50. ORA-11 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G031, G066
51. MSP-11 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G055, G066
52. RDG-12 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-09, ORA-01 | G003, G004, G066
53. ORA-12 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G031, G066
54. RDG-13 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G066
55. ORA-13 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G031, G066
56. RDG-14 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-09 | G003, G066
57. ORA-14 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G032, G036, G066
58. MSP-14 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G055, G066
59. RDG-15 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-09 | G012, G066
60. MSP-15 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite NUM-03 | G003, G056, G066
61. RDG-16 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G014, G066
62. ORA-16 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite ORA-15 | G032, G066
63. RDG-17 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite RDG-07 | G003, G015, G066
64. ORA-17 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G012, G066
65. NUM-19 | stage G1; Dutch and maths first; predicts unknown: by goal number, alternating domains | G040, G003, G066
66. ORA-19 | stage G1; Dutch and maths first; predicts unknown: after its prerequisite ORA-07 | G032, G034, G066
67. ART-04 | stage G1; predicts weak | G012, G082
68. WOR-01 | stage G1; predicts unknown: by goal number, alternating domains | G071
69. LTL-01 | stage G1; predicts unknown: by goal number, alternating domains | G099, G012
70. SEW-01 | stage G1; predicts unknown: by goal number, alternating domains | G003, G101
71. DIG-01 | stage G1; predicts unknown: by goal number, alternating domains | G012, G017
72. ART-01 | stage G1; predicts unknown: by goal number, alternating domains | G012
73. PHY-01 | stage G1; predicts unknown: by goal number, alternating domains | G085, G003
74. WOR-02 | stage G1; predicts unknown: by goal number, alternating domains | G071
75. LTL-02 | stage G1; predicts unknown: after its prerequisite LTL-01 | G018
76. SEW-02 | stage G1; predicts unknown: after its prerequisite SEW-01 | G012
77. ART-02 | stage G1; predicts unknown: by goal number, alternating domains | G012
78. WOR-03 | stage G1; predicts unknown: after its prerequisite WOR-02 | G071
79. LTL-03 | stage G1; predicts unknown: by goal number, alternating domains | G012
80. SEW-03 | stage G1; predicts unknown: by goal number, alternating domains | G003, G101
81. ART-03 | stage G1; predicts unknown: by goal number, alternating domains | G012
82. PHY-03 | stage G1; predicts unknown: by goal number, alternating domains | G085, G018
83. WOR-04 | stage G1; predicts unknown: after its prerequisite WOR-03 | G012
84. LTL-04 | stage G1; predicts unknown: by goal number, alternating domains | G012
85. SEW-04 | stage G1; predicts unknown: after its prerequisite SEW-01 | G003
86. DIG-04 | stage G1; predicts unknown: by goal number, alternating domains | G018, G012
87. PHY-04 | stage G1; predicts unknown: by goal number, alternating domains | G085
88. WOR-05 | stage G1; predicts unknown: by goal number, alternating domains | G071
89. LTL-05 | stage G1; predicts unknown: by goal number, alternating domains | G099
90. DIG-05 | stage G1; predicts unknown: after its prerequisite DIG-04 | G012, G083
91. ART-05 | stage G1; predicts unknown: by goal number, alternating domains | G018, G012
92. PHY-05 | stage G1; predicts unknown: by goal number, alternating domains | G085, G086
93. WOR-06 | stage G1; predicts unknown: after its prerequisite WOR-05 | G012, G071
94. LTL-06 | stage G1; predicts unknown: by goal number, alternating domains | G099
95. SEW-06 | stage G1; predicts unknown: by goal number, alternating domains | G099
96. SEW-05 | stage G1; predicts unknown: after its prerequisite SEW-06 | G003, G102
97. DIG-06 | stage G1; predicts unknown: after its prerequisite RDG-01 | G003, G018
98. ART-06 | stage G1; predicts unknown: after its prerequisite ART-04 | G012
99. WOR-07 | stage G1; predicts unknown: by goal number, alternating domains | G071, G012
100. LTL-07 | stage G1; predicts unknown: by goal number, alternating domains | G099
101. SEW-07 | stage G1; predicts unknown: by goal number, alternating domains | G103
102. DIG-07 | stage G1; predicts unknown: after its prerequisite ORA-04 | G088, G089
103. ART-07 | stage G1; predicts unknown: by goal number, alternating domains | G081
104. PHY-07 | stage G1; predicts unknown: by goal number, alternating domains | G085, G018
105. WOR-08 | stage G1; predicts unknown: after its prerequisite MSP-08 | G071
106. LTL-08 | stage G1; predicts unknown: by goal number, alternating domains | G018
107. SEW-08 | stage G1; predicts unknown: by goal number, alternating domains | G012
108. DIG-08 | stage G1; predicts unknown: by goal number, alternating domains | G088
109. ART-08 | stage G1; predicts unknown: by goal number, alternating domains | G012
110. PHY-08 | stage G1; predicts unknown: by goal number, alternating domains | G085, G084
111. WOR-09 | stage G1; predicts unknown: by goal number, alternating domains | G071
112. LTL-09 | stage G1; predicts unknown: by goal number, alternating domains | G099
113. SEW-09 | stage G1; predicts unknown: by goal number, alternating domains | G012
114. DIG-09 | stage G1; predicts unknown: by goal number, alternating domains | G088, G089
115. ART-09 | stage G1; predicts unknown: by goal number, alternating domains | G012
116. PHY-09 | stage G1; predicts unknown: by goal number, alternating domains | G085, G084
117. WOR-10 | stage G1; predicts unknown: by goal number, alternating domains | G072, G077
118. WOR-11 | stage G1; predicts unknown: after its prerequisite WOR-10 | G072, G078
119. SEW-10 | stage G1; predicts unknown: by goal number, alternating domains | G103, G095
120. DIG-10 | stage G1; predicts unknown: by goal number, alternating domains | G088, G017
121. ART-10 | stage G1; predicts unknown: by goal number, alternating domains | G012
122. PHY-10 | stage G1; predicts unknown: after its prerequisite WOR-02 | G018
123. DIG-02 | stage G1; predicts unknown: after its prerequisite DIG-01, PHY-10 | G012, G018
124. DIG-03 | stage G1; predicts unknown: after its prerequisite DIG-02 | G018
125. LTL-11 | stage G1; predicts unknown: after its prerequisite LTL-09 | G018
126. DIG-11 | stage G1; predicts unknown: by goal number, alternating domains | G089
127. ART-11 | stage G1; predicts unknown: after its prerequisite ART-01 | G012
128. PHY-11 | stage G1; predicts unknown: by goal number, alternating domains | G018
129. WOR-12 | stage G1; predicts unknown: after its prerequisite WOR-10 | G072
130. LTL-12 | stage G1; predicts unknown: by goal number, alternating domains | G099, G095
131. DIG-12 | stage G1; predicts unknown: after its prerequisite ORA-01 | G088, G017
132. ART-12 | stage G1; predicts unknown: by goal number, alternating domains | G012
133. PHY-12 | stage G1; predicts unknown: by goal number, alternating domains | G012
134. WOR-13 | stage G1; predicts unknown: after its prerequisite ORA-12 | G072
135. DIG-13 | stage G1; predicts unknown: by goal number, alternating domains | G088, G018
136. ART-13 | stage G1; predicts unknown: by goal number, alternating domains | G012
137. PHY-13 | stage G1; predicts unknown: by goal number, alternating domains | G085
138. WOR-14 | stage G1; predicts unknown: by goal number, alternating domains | G072
139. LTL-14 | stage G1; predicts unknown: after its prerequisite LTL-11 | G012
140. ART-14 | stage G1; predicts unknown: by goal number, alternating domains | G012
141. PHY-14 | stage G1; predicts unknown: by goal number, alternating domains | G085, G084
142. WOR-15 | stage G1; predicts unknown: by goal number, alternating domains | G073, G012
143. DIG-15 | stage G1; predicts unknown: by goal number, alternating domains | G018
144. ART-15 | stage G1; predicts unknown: by goal number, alternating domains | G081, G083
145. WOR-16 | stage G1; predicts unknown: by goal number, alternating domains | G073
146. WOR-17 | stage G1; predicts unknown: by goal number, alternating domains | G073
147. WOR-18 | stage G1; predicts unknown: by goal number, alternating domains | G073
148. WOR-19 | stage G1; predicts unknown: by goal number, alternating domains | G073
149. WOR-20 | stage G1; predicts unknown: by goal number, alternating domains | G073
150. WOR-21 | stage G1; predicts unknown: by goal number, alternating domains | G012
151. WOR-23 | stage G1; predicts unknown: by goal number, alternating domains | G074
152. NUM-13 | stage G2; Dutch and maths first; predicts moderate | G003, G041, G044, G066
153. WRT-03 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite WRT-02 | G022, G003, G066
154. MSP-04 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite MSP-02, NUM-13 | G003, G054, G066
155. MSP-07 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite MSP-05 | G003, G054, G066
156. RDG-08 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite RDG-07 | G003, G066
157. WRT-08 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite WRT-06, WRT-07 | G018, G022, G066
158. ORA-08 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite ORA-07 | G031, G066
159. RDG-10 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite RDG-09 | G004, G066
160. RDG-11 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite RDG-07 | G116, G013, G066
161. MSP-12 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite MSP-11 | G055, G066
162. WRT-13 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite WRT-06, WRT-08 | G003, G022, G066
163. MSP-13 | stage G2; Dutch and maths first; predicts unknown: by goal number, alternating domains | G003, G055, G066
164. NUM-14 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite NUM-01, NUM-13 | G003, G041, G066
165. NUM-15 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite NUM-10, NUM-13 | G003, G040, G066
166. NUM-16 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite NUM-14 | G003, G040, G066
167. MSP-16 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite MSP-15 | G003, G056, G066
168. NUM-17 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite NUM-16 | G040, G003, G066
169. RDG-18 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite RDG-02 | G003, G004, G066
170. NUM-18 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite NUM-17 | G003, G040, G066
171. NUM-20 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite NUM-19 | G003, G041, G066
172. ORA-20 | stage G2; Dutch and maths first; predicts unknown: after its prerequisite ORA-19 | G003, G034, G066
173. DIG-14 | stage G2; predicts unknown: after its prerequisite DIG-13 | G093, G092
174. PHY-02 | stage G2; predicts unknown: after its prerequisite PHY-01 | G085, G018
175. PHY-06 | stage G2; predicts unknown: by goal number, alternating domains | G085
176. LTL-10 | stage G2; predicts unknown: after its prerequisite LTL-09 | G099
177. LTL-13 | stage G2; predicts unknown: after its prerequisite LTL-09 | G099
178. DIG-16 | stage G2; predicts unknown: after its prerequisite DIG-15 | G018
179. WOR-22 | stage G2; predicts unknown: after its prerequisite WOR-21 | G080, G033
180. NUM-21 | stage G3; Dutch and maths first; predicts moderate | G003, G041, G149, G066
181. WRT-21 | stage G3; Dutch and maths first; predicts unknown: lasting trainable first | G002, G022, G066
182. RDG-19 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
183. WRT-14 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G018, G066
184. ORA-21 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G031, G066
185. MSP-17 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G039, G003, G066
186. RDG-21 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite RDG-19 | G003, G004, G066
187. NUM-23 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-21 | G002, G003, G066
188. WRT-15 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite WRT-14 | G003, G022, G066
189. ORA-22 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite ORA-21 | G002, G031, G066
190. MSP-18 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
191. RDG-22 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
192. RDG-23 | stage G3; Dutch and maths first; predicts weak | G002, G004, G119, G066
193. NUM-24 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-21 | G002, G003, G066
194. WRT-16 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G022, G002, G066
195. ORA-23 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G031, G066
196. MSP-19 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G163, G066
197. NUM-25 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-24 | G040, G002, G066
198. WRT-17 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G130, G066
199. ORA-24 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite ORA-23 | G002, G031, G066
200. RDG-24 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G004, G066
201. NUM-27 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-21 | G002, G003, G066
202. ORA-25 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite ORA-21 | G141, G066
203. MSP-21 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G058, G066
204. MSP-20 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-19, MSP-21 | G002, G003, G066
205. RDG-25 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
206. NUM-28 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
207. ORA-26 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G141, G066
208. MSP-22 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-19 | G060, G066
209. RDG-26 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite RDG-22 | G004, G066
210. NUM-29 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
211. WRT-22 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
212. WRT-23 | stage G3; Dutch and maths first; predicts unknown: lasting trainable first | G002, G003, G066
213. ORA-27 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
214. MSP-23 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G164, G066
215. RDG-27 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
216. NUM-30 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-29 | G003, G040, G066
217. ORA-28 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite ORA-27 | G002, G031, G066
218. MSP-24 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
219. RDG-28 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite RDG-27 | G002, G003, G066
220. NUM-31 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-29 | G041, G147, G066
221. WRT-24 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite WRT-23 | G022, G002, G066
222. ORA-30 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite ORA-28 | G002, G031, G066
223. MSP-25 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-24 | G003, G002, G066
224. RDG-29 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite RDG-27 | G004, G118, G066
225. NUM-34 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-21 | G041, G003, G066
226. ORA-31 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G031, G066
227. MSP-26 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
228. RDG-30 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G004, G066
229. NUM-35 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G042, G003, G066
230. WRT-26 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite WRT-14 | G139, G140, G066
231. ORA-32 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G031, G066
232. MSP-27 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G167, G066
233. RDG-31 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
234. NUM-36 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-35 | G003, G002, G066
235. WRT-27 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
236. ORA-33 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G031, G066
237. MSP-28 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-27 | G003, G002, G066
238. RDG-32 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite RDG-27 | G003, G002, G066
239. NUM-37 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G157, G066
240. WRT-28 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
241. ORA-34 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G031, G066
242. MSP-29 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
243. RDG-33 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
244. NUM-39 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G039, G003, G066
245. WRT-29 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G001, G003, G066
246. ORA-35 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
247. MSP-30 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
248. RDG-34 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
249. NUM-41 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-31 | G041, G003, G066
250. ORA-36 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
251. MSP-31 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
252. RDG-35 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
253. NUM-42 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite NUM-41 | G040, G003, G066
254. ORA-37 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
255. MSP-32 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G170, G171, G066
256. RDG-36 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G003, G066
257. ORA-38 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
258. MSP-33 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-17 | G054, G003, G066
259. ORA-39 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G032, G066
260. MSP-34 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G054, G003, G066
261. RDG-38 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite RDG-27, ORA-24 | G001, G003, G066
262. ORA-40 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
263. MSP-35 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-19 | G054, G003, G066
264. RDG-39 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G001, G003, G066
265. ORA-41 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
266. RDG-37 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite ORA-41 | G002, G123, G066
267. MSP-37 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-18 | G003, G054, G066
268. ORA-42 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
269. MSP-38 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite MSP-27 | G003, G055, G066
270. ORA-43 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
271. WRT-18 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite WRT-17, ORA-43 | G002, G003, G066
272. MSP-39 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G055, G003, G066
273. ORA-44 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
274. ORA-45 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
275. ORA-46 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
276. ORA-47 | stage G3; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
277. PHY-32 | stage G3; predicts unknown: short-term trainable first | G085, G141
278. WOR-24 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G175
279. LTL-15 | stage G3; predicts unknown: by rank in its domain, alternating domains | G099, G095
280. SEW-11 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G103
281. DIG-17 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G202
282. ART-16 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G189
283. PHY-15 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G018
284. WOR-25 | stage G3; predicts unknown: by rank in its domain, alternating domains | G071, G003
285. LTL-16 | stage G3; predicts unknown: by rank in its domain, alternating domains | G099
286. SEW-12 | stage G3; predicts unknown: by rank in its domain, alternating domains | G103, G101
287. DIG-18 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G202
288. ART-17 | stage G3; predicts unknown: by rank in its domain, alternating domains | G081, G194
289. PHY-17 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G084
290. WOR-26 | stage G3; predicts unknown: after its prerequisite WOR-25 | G003, G071
291. LTL-17 | stage G3; predicts unknown: after its prerequisite LTL-15 | G099, G003
292. SEW-13 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G103
293. DIG-20 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G017
294. ART-18 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
295. PHY-18 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G084
296. WOR-27 | stage G3; predicts unknown: after its prerequisite WOR-25 | G071, G175
297. LTL-18 | stage G3; predicts unknown: after its prerequisite LTL-17 | G141, G095
298. SEW-14 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
299. DIG-22 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G202
300. ART-19 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G189
301. PHY-19 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085
302. WOR-28 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G071
303. LTL-19 | stage G3; predicts unknown: by rank in its domain, alternating domains | G099, G095
304. SEW-15 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G103
305. DIG-23 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
306. ART-20 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
307. PHY-21 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G084
308. WOR-29 | stage G3; predicts unknown: by rank in its domain, alternating domains | G071, G003
309. LTL-20 | stage G3; predicts unknown: by rank in its domain, alternating domains | G095, G141
310. SEW-16 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G216
311. DIG-24 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G202
312. ART-21 | stage G3; predicts unknown: by rank in its domain, alternating domains | G081, G189
313. PHY-22 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G084
314. WOR-30 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G141
315. LTL-21 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G002
316. WRT-30 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite LTL-21 | G001, G022, G066
317. SEW-17 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
318. DIG-25 | stage G3; predicts unknown: after its prerequisite DIG-24 | G202, G003
319. ART-22 | stage G3; predicts unknown: after its prerequisite ART-21 | G003, G189
320. PHY-23 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G084
321. WOR-31 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G181
322. LTL-22 | stage G3; predicts unknown: by rank in its domain, alternating domains | G099, G141
323. SEW-18 | stage G3; predicts unknown: after its prerequisite SEW-16 | G003
324. DIG-26 | stage G3; predicts unknown: by rank in its domain, alternating domains | G202, G003
325. ART-23 | stage G3; predicts unknown: by rank in its domain, alternating domains | G081, G189
326. PHY-24 | stage G3; predicts unknown: after its prerequisite PHY-23 | G085, G084
327. WOR-32 | stage G3; predicts unknown: after its prerequisite WOR-28 | G141, G003
328. LTL-23 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G210
329. WRT-25 | stage G3; Dutch and maths first; predicts unknown: after its prerequisite LTL-23 | G003, G022, G066
330. SEW-19 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G141
331. DIG-27 | stage G3; predicts unknown: after its prerequisite DIG-26 | G141, G176
332. ART-24 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G189
333. PHY-25 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G141
334. WOR-33 | stage G3; predicts unknown: by rank in its domain, alternating domains | G178
335. LTL-25 | stage G3; predicts unknown: by rank in its domain, alternating domains | G099
336. SEW-21 | stage G3; predicts unknown: after its prerequisite SEW-13 | G103, G101
337. DIG-28 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G202
338. ART-25 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G189
339. PHY-26 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G018
340. WOR-34 | stage G3; predicts unknown: after its prerequisite WOR-33 | G071, G175
341. LTL-26 | stage G3; predicts unknown: by rank in its domain, alternating domains | G018
342. SEW-22 | stage G3; predicts unknown: by rank in its domain, alternating domains | G099, G003
343. DIG-32 | stage G3; predicts unknown: by rank in its domain, alternating domains | G141, G003
344. ART-26 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
345. PHY-28 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G018
346. WOR-37 | stage G3; predicts unknown: by rank in its domain, alternating domains | G071, G175
347. LTL-29 | stage G3; predicts unknown: by rank in its domain, alternating domains | G018
348. SEW-23 | stage G3; predicts unknown: by rank in its domain, alternating domains | G018
349. DIG-33 | stage G3; predicts unknown: by rank in its domain, alternating domains | G141, G207
350. ART-27 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G195
351. PHY-29 | stage G3; predicts unknown: by rank in its domain, alternating domains | G141, G002
352. WOR-38 | stage G3; predicts unknown: by rank in its domain, alternating domains | G077, G176
353. LTL-30 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
354. SEW-24 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003
355. DIG-34 | stage G3; predicts unknown: by rank in its domain, alternating domains | G018
356. ART-28 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G189
357. PHY-30 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G141
358. WOR-39 | stage G3; predicts unknown: after its prerequisite WOR-38 | G072, G178
359. SEW-25 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G103
360. ART-29 | stage G3; predicts unknown: by rank in its domain, alternating domains | G081, G018
361. PHY-31 | stage G3; predicts unknown: by rank in its domain, alternating domains | G085, G002
362. WOR-40 | stage G3; predicts unknown: by rank in its domain, alternating domains | G178
363. SEW-26 | stage G3; predicts unknown: by rank in its domain, alternating domains | G003, G103
364. ART-30 | stage G3; predicts unknown: after its prerequisite ART-26 | G189, G141
365. WOR-41 | stage G3; predicts unknown: by rank in its domain, alternating domains | G178
366. SEW-27 | stage G3; predicts unknown: by rank in its domain, alternating domains | G103, G003
367. ART-31 | stage G3; predicts unknown: by rank in its domain, alternating domains | G189, G141
368. PHY-33 | stage G3; predicts unknown: by rank in its domain, alternating domains | G198
369. WOR-42 | stage G3; predicts unknown: by rank in its domain, alternating domains | G072
370. ART-32 | stage G3; predicts unknown: after its prerequisite ART-21 | G189, G141
371. WOR-43 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073, G177
372. WOR-44 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073, G177
373. WOR-45 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073, G186
374. WOR-46 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073, G177
375. WOR-47 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073, G177
376. WOR-48 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073, G177
377. WOR-49 | stage G3; predicts unknown: by rank in its domain, alternating domains | G074, G176
378. WOR-50 | stage G3; predicts unknown: by rank in its domain, alternating domains | G073
379. WOR-51 | stage G3; predicts unknown: after its prerequisite WOR-25 | G003, G071
380. WOR-52 | stage G3; predicts unknown: by rank in its domain, alternating domains | G141, G175
381. WOR-54 | stage G3; predicts unknown: by rank in its domain, alternating domains | G141, G095
382. RDG-20 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G002, G066
383. NUM-22 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G039, G002, G066
384. WRT-19 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G132, G066
385. ORA-29 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G031, G066
386. MSP-36 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G054, G166, G066
387. NUM-26 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G039, G003, G066
388. WRT-20 | stage G4; Dutch and maths first; predicts unknown: after its prerequisite WRT-19 | G132, G134, G066
389. ORA-48 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G032, G066
390. NUM-32 | stage G4; Dutch and maths first; predicts unknown: after its prerequisite NUM-22 | G039, G003, G066
391. ORA-49 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G002, G142, G066
392. NUM-33 | stage G4; Dutch and maths first; predicts unknown: after its prerequisite NUM-32 | G039, G003, G066
393. NUM-38 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G039, G066
394. NUM-40 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G040, G066
395. DIG-31 | stage G4; predicts unknown: short-term trainable first | G202, G206
396. WOR-35 | stage G4; predicts unknown: by rank in its domain, alternating domains | G071, G175
397. LTL-24 | stage G4; predicts unknown: by rank in its domain, alternating domains | G018, G016
398. SEW-20 | stage G4; predicts unknown: by rank in its domain, alternating domains | G003
399. DIG-19 | stage G4; predicts unknown: by rank in its domain, alternating domains | G003, G202
400. PHY-16 | stage G4; predicts unknown: by rank in its domain, alternating domains | G085, G018
401. WOR-36 | stage G4; predicts unknown: by rank in its domain, alternating domains | G071, G183
402. LTL-27 | stage G4; predicts unknown: by rank in its domain, alternating domains | G018, G211
403. DIG-21 | stage G4; predicts unknown: by rank in its domain, alternating domains | G003
404. PHY-20 | stage G4; predicts unknown: by rank in its domain, alternating domains | G085, G084
405. WOR-53 | stage G4; predicts unknown: by rank in its domain, alternating domains | G072, G141
406. LTL-28 | stage G4; predicts unknown: by rank in its domain, alternating domains | G099
407. DIG-29 | stage G4; predicts unknown: by rank in its domain, alternating domains | G003, G089
408. PHY-27 | stage G4; predicts unknown: by rank in its domain, alternating domains | G085, G084
409. DIG-30 | stage G4; predicts unknown: by rank in its domain, alternating domains | G202, G205
410. DIG-35 | stage G4; predicts unknown: by rank in its domain, alternating domains | G202, G089
411. PHY-37 | stage G3; predicts unknown: after its prerequisite PHY-22 | G085, G264
412. RDG-40 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G001, G066
413. NUM-53 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G040, G066
414. RDG-41 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G001, G217, G066
415. RDG-55 | stage G4; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G004, G066
416. RDG-42 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G218, G217, G066
417. NUM-43 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
418. WRT-31 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
419. ORA-50 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G031, G217, G066
420. MSP-40 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G054, G066
421. RDG-43 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G218, G066
422. NUM-45 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
423. WRT-32 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-31 | G022, G003, G066
424. ORA-51 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G031, G217, G066
425. MSP-41 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G054, G066
426. RDG-44 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G066
427. NUM-46 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-45 | G003, G041, G066
428. WRT-33 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
429. ORA-52 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite ORA-51 | G031, G217, G066
430. MSP-42 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G054, G066
431. RDG-45 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G218, G066
432. NUM-47 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
433. WRT-34 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
434. ORA-53 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite ORA-50 | G218, G066
435. RDG-46 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
436. NUM-48 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G230, G066
437. MSP-43 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite MSP-42, NUM-48 | G054, G003, G066
438. WRT-35 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
439. ORA-54 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G031, G217, G066
440. MSP-44 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G054, G003, G066
441. RDG-47 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
442. NUM-49 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-48 | G003, G158, G066
443. WRT-36 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
444. ORA-55 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
445. MSP-46 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite MSP-40 | G003, G158, G066
446. RDG-48 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
447. NUM-50 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
448. WRT-37 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
449. ORA-56 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite ORA-55 | G031, G217, G066
450. MSP-47 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G018, G066
451. RDG-49 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
452. NUM-51 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-50 | G003, G040, G066
453. WRT-38 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
454. ORA-57 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G031, G217, G066
455. MSP-48 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite MSP-47 | G003, G054, G066
456. RDG-50 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
457. NUM-52 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-51 | G041, G003, G066
458. WRT-39 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-37 | G022, G217, G066
459. ORA-58 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite ORA-56, ORA-57 | G031, G018, G066
460. MSP-49 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G066
461. RDG-51 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G218, G066
462. NUM-54 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G040, G003, G066
463. WRT-41 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-37 | G022, G132, G066
464. ORA-59 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G031, G217, G066
465. MSP-50 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite MSP-48 | G055, G066
466. RDG-52 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G004, G219, G066
467. NUM-55 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-54, NUM-48 | G003, G040, G066
468. WRT-42 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G018, G066
469. ORA-60 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G032, G066
470. MSP-51 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G055, G066
471. RDG-53 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite RDG-44 | G004, G118, G066
472. NUM-56 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-48 | G003, G040, G066
473. WRT-43 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G018, G066
474. ORA-61 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G032, G224, G066
475. MSP-52 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite MSP-51 | G055, G158, G066
476. NUM-57 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G040, G066
477. WRT-44 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-43 | G218, G003, G066
478. ORA-62 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G218, G217, G066
479. MSP-53 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G055, G066
480. NUM-58 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G040, G066
481. WRT-45 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-43 | G003, G218, G066
482. ORA-63 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G032, G066
483. MSP-54 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G158, G066
484. NUM-59 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-58, NUM-51 | G003, G040, G066
485. WRT-46 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G022, G066
486. ORA-64 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G032, G034, G066
487. MSP-55 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-49 | G056, G003, G066
488. NUM-60 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-59 | G003, G158, G066
489. WRT-47 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-46 | G022, G217, G066
490. ORA-65 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G032, G066
491. MSP-56 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G056, G066
492. NUM-61 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
493. WRT-48 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-46 | G022, G218, G066
494. ORA-66 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G032, G066
495. MSP-57 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-49 | G056, G003, G066
496. NUM-62 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-61 | G003, G158, G066
497. WRT-49 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite WRT-43, WRT-46 | G022, G217, G066
498. ORA-67 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G032, G066
499. MSP-58 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-51 | G003, G054, G066
500. NUM-63 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G042, G003, G066
501. ORA-68 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G032, G003, G066
502. MSP-59 | stage G5; Dutch and maths first; predicts unknown: after its prerequisite NUM-61 | G003, G158, G066
503. NUM-64 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G042, G066
504. ORA-69 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G217, G066
505. MSP-60 | stage G5; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G054, G158, G066
506. PHY-40 | stage G5; predicts unknown: lasting trainable first | G085, G018
507. WOR-55 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G071
508. LTL-31 | stage G5; predicts unknown: by rank in its domain, alternating domains | G099, G265
509. SEW-28 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
510. DIG-36 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G202
511. ART-33 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081, G218
512. PHY-34 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G199
513. FRA-01 | stage G5; predicts unknown: by rank in its domain, alternating domains | G250, G244
514. WOR-56 | stage G5; predicts unknown: after its prerequisite WOR-55 | G003, G071
515. LTL-32 | stage G5; predicts unknown: by rank in its domain, alternating domains | G099, G003
516. SEW-29 | stage G5; predicts unknown: after its prerequisite SEW-28 | G003, G265
517. DIG-37 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G201
518. ART-34 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081, G261
519. PHY-35 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G264
520. FRA-02 | stage G5; predicts unknown: after its prerequisite FRA-01 | G251, G069
521. WOR-57 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G255
522. LTL-33 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
523. SEW-30 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
524. DIG-38 | stage G5; predicts unknown: by rank in its domain, alternating domains | G202, G003
525. ART-35 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G081
526. PHY-36 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085
527. FRA-03 | stage G5; predicts unknown: after its prerequisite FRA-01 | G249, G245
528. WOR-58 | stage G5; predicts unknown: by rank in its domain, alternating domains | G071, G255
529. LTL-34 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
530. SEW-31 | stage G5; predicts unknown: after its prerequisite SEW-30 | G103, G003
531. DIG-39 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G018
532. ART-36 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081, G261
533. PHY-38 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G264
534. FRA-04 | stage G5; predicts unknown: after its prerequisite FRA-03 | G249, G254
535. WOR-59 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G255
536. LTL-35 | stage G5; predicts unknown: after its prerequisite LTL-34 | G099, G265
537. SEW-32 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
538. DIG-40 | stage G5; predicts unknown: by rank in its domain, alternating domains | G018
539. ART-37 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081, G261
540. PHY-39 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G264
541. FRA-05 | stage G5; predicts unknown: after its prerequisite FRA-03 | G003, G245
542. WOR-60 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G071
543. LTL-36 | stage G5; predicts unknown: after its prerequisite LTL-35 | G018, G265
544. SEW-33 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
545. DIG-41 | stage G5; predicts unknown: by rank in its domain, alternating domains | G018, G201
546. ART-38 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081, G261
547. FRA-06 | stage G5; predicts unknown: after its prerequisite FRA-05 | G003, G245
548. WOR-61 | stage G5; predicts unknown: by rank in its domain, alternating domains | G218, G003
549. LTL-37 | stage G5; predicts unknown: by rank in its domain, alternating domains | G099, G265
550. SEW-34 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
551. DIG-42 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G201
552. ART-39 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081
553. PHY-41 | stage G5; predicts unknown: by rank in its domain, alternating domains | G018
554. FRA-07 | stage G5; predicts unknown: after its prerequisite FRA-04 | G248, G245
555. WOR-62 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G072
556. LTL-38 | stage G5; predicts unknown: after its prerequisite LTL-34 | G018, G265
557. SEW-35 | stage G5; predicts unknown: by rank in its domain, alternating domains | G099, G265
558. DIG-44 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G201
559. ART-40 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G218
560. PHY-42 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G265
561. FRA-08 | stage G5; predicts unknown: after its prerequisite FRA-05 | G247, G003
562. WOR-63 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G188
563. LTL-39 | stage G5; predicts unknown: by rank in its domain, alternating domains | G218
564. SEW-36 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G103
565. DIG-45 | stage G5; predicts unknown: by rank in its domain, alternating domains | G202, G201
566. ART-41 | stage G5; predicts unknown: by rank in its domain, alternating domains | G218, G261
567. PHY-43 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G265
568. FRA-09 | stage G5; predicts unknown: after its prerequisite FRA-05 | G003, G247
569. WOR-64 | stage G5; predicts unknown: by rank in its domain, alternating domains | G073, G003
570. LTL-42 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003
571. SEW-37 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
572. DIG-46 | stage G5; predicts unknown: by rank in its domain, alternating domains | G202, G201
573. ART-42 | stage G5; predicts unknown: by rank in its domain, alternating domains | G081, G261
574. PHY-44 | stage G5; predicts unknown: by rank in its domain, alternating domains | G085, G272
575. FRA-10 | stage G5; predicts unknown: after its prerequisite FRA-07 | G248
576. WOR-65 | stage G5; predicts unknown: by rank in its domain, alternating domains | G073, G188
577. SEW-38 | stage G5; predicts unknown: after its prerequisite SEW-37 | G018
578. DIG-47 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G018
579. PHY-45 | stage G5; predicts unknown: by rank in its domain, alternating domains | G018, G273
580. WOR-66 | stage G5; predicts unknown: after its prerequisite WOR-65 | G073, G003
581. SEW-39 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
582. DIG-48 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G202
583. PHY-46 | stage G5; predicts unknown: by rank in its domain, alternating domains | G218, G265
584. WOR-67 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G188
585. SEW-40 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G265
586. DIG-49 | stage G5; predicts unknown: after its prerequisite DIG-36 | G202, G201
587. WOR-68 | stage G5; predicts unknown: by rank in its domain, alternating domains | G073, G188
588. SEW-41 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G103
589. DIG-50 | stage G5; predicts unknown: by rank in its domain, alternating domains | G202, G201
590. WOR-70 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G073
591. SEW-42 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G018
592. WOR-71 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G188
593. SEW-43 | stage G5; predicts unknown: after its prerequisite SEW-33 | G218
594. WOR-72 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G258
595. SEW-44 | stage G5; predicts unknown: after its prerequisite SEW-33 | G018, G218
596. WOR-73 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G188
597. WOR-74 | stage G5; predicts unknown: by rank in its domain, alternating domains | G218, G256
598. WOR-76 | stage G5; predicts unknown: by rank in its domain, alternating domains | G003, G260
599. RDG-54 | stage G6; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G004, G066
600. NUM-44 | stage G6; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G041, G066
601. WRT-40 | stage G6; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G223, G134, G066
602. MSP-45 | stage G6; Dutch and maths first; predicts unknown: by rank in its domain, alternating domains | G003, G054, G066
603. WOR-69 | stage G6; predicts unknown: by rank in its domain, alternating domains | G003, G188
604. LTL-40 | stage G6; predicts unknown: by rank in its domain, alternating domains | G211, G282
605. DIG-43 | stage G6; predicts unknown: by rank in its domain, alternating domains | G202, G003
606. FRA-11 | stage G6; predicts unknown: by rank in its domain, alternating domains | G248, G245
607. WOR-75 | stage G6; predicts unknown: by rank in its domain, alternating domains | G003, G188
608. LTL-41 | stage G6; predicts unknown: by rank in its domain, alternating domains | G283
609. FRA-12 | stage G6; predicts unknown: by rank in its domain, alternating domains | G248, G245
