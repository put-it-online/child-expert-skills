# Vision signals

A pattern in the results of eye tests done by a professional. The app tests no eyes, so nothing
in its own data can show it.

## Contents

- OTS-06: The eye test was insufficient twice at about three

### OTS-06: The eye test was insufficient twice at about three
- statement: Has a professional tested the eyes of a child of three twice, with an insufficient result both times, while the parent knows of no follow-up, such as the advice to go to an eye doctor?
- ages: 2-4
- school-year: K0, K1, K2
- data: not measured yet: the parent's dated note of each eye test by a professional, with the result as it was told and whether a follow-up was agreed; a missed tap or a wrong answer in the app is never such a note
- persistence: two insufficient results at about three, the first test and its repeat, in different weeks; one insufficient result, or two tests in one bad week, never makes this signal hold; notes that name no follow-up count as none known; when the professional already advised an eye doctor, also after one test, that is a follow-up: this signal does not hold, and ${CLAUDE_SKILL_DIR}/urgent-notes.md says what the parent reads about that advice
- false-positives: of 52 Dutch children with two insufficient results at 3;0 and no known referral, 26 had a sufficient result at 3;9 and in 2 a lazy eye was found; this share explains the calm wording and is never a reason to wait; a test the child did not cooperate with is no insufficient result
- parent-message: Bij je kind gaf de oogtest twee keer geen voldoende resultaat. Dat hoeft niet te betekenen dat er iets mis is, maar het is wel goed om het nu te bespreken en niet af te wachten.
- referral: het CLB als je kind al naar school gaat (gratis, je mag zelf contact opnemen), of bij de huisarts of de kinderarts; vertel wat er uit de oogtest kwam en vraag of je kind naar de oogarts kan; wacht niet op een volgende test
- in-care: Neem het resultaat van elke oogtest mee naar de volgende sessie bij de ergotherapeut. Vraag intussen al aan wie de oogtest deed hoe het nu verder gaat: wacht daarvoor niet op die sessie.
- home-watch: Schrijf op wanneer de oogtest was, wat erover gezegd werd en of er een vervolg afgesproken is. Noteer ook wat je zelf opvalt als je kind naar iets kijkt.
- origin: evidence
- grade: limited
- sources: S534, S554, S555, S545

In a Dutch study of eye tests in youth health care, 52 children had an insufficient result twice
at 3;0 while no referral was known. At 3;9, 26 of them had a sufficient result, 12 were referred
and in 2 a lazy eye was found; for 11 there was no usable result (S534). This is a selected
group: under the Dutch guideline a second insufficient test already means a referral. So the
figure shows that a later result is often sufficient, and never that waiting is fine. A good test
does not settle it either: of 77 children in whom a lazy eye was found at 3;9 and who had been
tested at 3;0, 38 had passed then (S534), so a parent who has doubts after a good result can ask
as well.

The study gives a Dutch route. The Flemish one: the CLB tests the eyes for the risk of a lazy
eye at the contact in the first kindergarten class or at three (S554), and Kind en Gezin has an
eye test at 30 months (S555). An advice to go to an eye doctor that is not followed yet is an urgent
note (`${CLAUDE_SKILL_DIR}/urgent-notes.md`).
The CLB is free and parents can contact it themselves (S545). Inferences: that the parent's note of the results is enough for
this signal, and the doctor as the way in for a child who is not at school yet. This skill's own
choices: the two tests fall in different weeks, a test without cooperation does not count, notes
that name no follow-up count as none known, and the parent of a child in occupational therapy also asks the one who did the test, so that
nothing waits for a session. The home-watch names no signs, because the claims behind this file
give none.
