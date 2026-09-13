# Example: how a teacher uses TutorLab

This follows one teacher and one learner through a week. It shows what the
teacher does, what the application shows her, and why. Every value is exact.
Use it to check your understanding of the rules in the README.

Ms. Okafor teaches a middle school math class. Maya is one of her students.
Maya is working on two skills: fractions and decimals.

## Monday: Maya practices

Maya opens the tutoring platform. The AI tutor gives her a fractions problem.
She gets it right. The system records this as her first event, position 0.

The tutor gives her another fractions problem. Right again. Position 1.

Ms. Okafor has assigned one decimals problem for homework. Maya gets it wrong.
Position 2.

The tutor gives her a third fractions problem. Right. Position 3.

The tutor moves her to decimals and gives her two problems. She gets both
right. Positions 4 and 5.

The tutor gives her one more fractions problem. She gets it wrong. Position 6.

One more decimals problem. Right. Position 7.

Maya's history after Monday:

| Position | Skill | Result | Who gave it |
|---|---|---|---|
| 0 | fractions | correct | AI tutor |
| 1 | fractions | correct | AI tutor |
| 2 | decimals | incorrect | Ms. Okafor |
| 3 | fractions | correct | AI tutor |
| 4 | decimals | correct | AI tutor |
| 5 | decimals | correct | AI tutor |
| 6 | fractions | incorrect | AI tutor |
| 7 | decimals | correct | AI tutor |

## Monday evening: Ms. Okafor checks in

Ms. Okafor opens Maya's page. It shows Maya's mastery right now, which means as
of her latest event, position 7.

The page shows:

| Skill | Level |
|---|---|
| decimals | Mastered |
| fractions | Practicing |

Why decimals is Mastered: Maya's three most recent decimals attempts are
positions 4, 5, and 7. All three are correct.

Why fractions is Practicing: her three most recent fractions attempts are
positions 1, 3, and 6. Position 6 was wrong. Three in a row correct is
required, and she does not have that right now.

Ms. Okafor is surprised. Maya was doing well on fractions. She wants to see
when it changed.

## Looking back in time

Ms. Okafor changes the position on Maya's page to see mastery as of earlier
points. The application only looks at events up to and including the position
she asks for.

**As of position 3.** Fractions is Mastered. Positions 0, 1, and 3 are three
correct in a row. Decimals is Practicing. It has one attempt, position 2, and
it was wrong. One attempt of any result means Practicing.

**As of position 6.** Fractions has dropped to Practicing. The three most
recent fractions attempts are now 1, 3, and 6, and 6 was wrong. Decimals is
still Practicing.

**As of position 1.** Fractions is Practicing. Two correct attempts is not
three. Decimals does not appear at all, because Maya had not attempted it yet.

So the drop happened at position 6.

## Comparing two points

Ms. Okafor asks the application what changed between position 3 and position 7.
It compares mastery at both points and lists only the skills that changed.

The answer:

- Fractions went from Mastered to Practicing. Reported as a regression
- Decimals went from Practicing to Mastered. Reported as an improvement

If she instead compared position 1 to position 2, the answer would be a single
item: decimals, from not yet attempted to Practicing. The application reports
this as newly seen. Fractions is not mentioned because it did not change.

## Wednesday: the mistake

A student named Noah tells Ms. Okafor that on Monday he used a shared laptop
that was still logged in as Maya, and he answered a fractions problem before he
noticed. Ms. Okafor checks the log. The fractions attempt at position 6, the
wrong one, was Noah's.

It should not count against Maya. But it also cannot be erased. This is a
record of what happened in the system, and the school keeps those.

Ms. Okafor voids position 6. She gives the reason "recorded against the wrong
student."

The application adds a new event at position 8. It says: position 6 is voided,
by Ms. Okafor, for this reason, at this time. The original attempt at position 6
is still in the history. Nothing was deleted.

Maya's history after Wednesday:

| Position | What it is |
|---|---|
| 0 | fractions, correct |
| 1 | fractions, correct |
| 2 | decimals, incorrect |
| 3 | fractions, correct |
| 4 | decimals, correct |
| 5 | decimals, correct |
| 6 | fractions, incorrect. Still here, now voided |
| 7 | decimals, correct |
| 8 | void of position 6, by Ms. Okafor, "recorded against the wrong student" |

## What the void changed

Position 6 no longer counts toward mastery. This applies to every question the
application answers, including questions about points in history before the
void was recorded.

**Maya's page, right now.** Fractions is Mastered. Her three most recent
fractions attempts that count are positions 0, 1, and 3. All correct. Decimals
is Mastered as before.

**As of position 6.** This is the important case. On Monday, asking about
position 6 gave fractions Practicing. Today it gives fractions Mastered. The
attempt at position 6 is ignored, so the three most recent that count are 0,
1, and 3.

The void was recorded at position 8, which is after position 6. The answer for
position 6 still changed. This is what the README means by voiding applying to
every point in history. The history did not change. The answers computed from
it did.

**Comparing position 6 to position 8.** Both points are evaluated with the void
applied. Fractions is Mastered at both, so fractions is not in the report, even
though the answer for position 6 changed on Wednesday. The change was to the
answer for position 6 itself, not to anything between 6 and 8.

Decimals is in the report: Practicing at position 6 and Mastered at position 8.
That improvement comes from the correct answer at position 7 and has nothing to
do with the void.

## Friday: the researcher

A researcher on the platform team wants to know whether the AI tutor made good
choices for Maya. She asks for Maya's full history. She gets all nine events in
order, including the voided attempt at 6 and the void event at 8. She can see
what happened and what was later corrected.

She asks for two events starting at position 6 and gets positions 6 and 7.

## Things the application refuses

Each of these is an error:

- Voiding position 6 again. It is already voided
- Voiding position 8. That is a void event, not an attempt
- Voiding position 42. Maya has no event 42
- Voiding position 0 for Noah. Noah has no history in this system

## The three pages

The front page lists every learner with their attempt count and how many skills
are Mastered and Practicing.

A learner's page shows their current mastery table and their most recent
events. Adding a position to the address shows mastery as of that point.

The timeline page samples a learner's mastery at many points across their whole
history and shows how many skills were Mastered at each one. This is the page
Ms. Okafor opens on Monday mornings for her whole class. It is the page that is
slow for learners with tens of thousands of attempts.
