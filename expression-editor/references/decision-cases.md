# Contextual decision cases — v1.3.1

**Authority:** These are default judgments. When supplied human review requires a different scoped outcome, [human editorial authority](human-authority.md) takes precedence. Preserve the human's requested change while choosing a faithful implementation; do not cite a retention example to dismiss it. Grammar explanations do not override a human clarity or concision requirement.


Use these cases when reviewing repetition, protection, imperatives, indirect wording or a disputed human correction. They are short **development calibration cases**, drawn from the November 17 feedback and the revised 0047/0077/0043 drafts, plus explicitly synthetic contrasts. They have been used to design this version and are not a held-out test set, native-editor approval of every candidate, or measured evidence of accuracy.

The numbered decisions concern the supplied context, not a ban on a phrase. Examples are not sentence templates. Locate full passages in the actual input before making patches; excerpts and ellipses here are not patch coordinates. A semantic candidate does not override the executable permissions in [execution](execution.md). Current 42 rule IDs and deductions remain unchanged.

## D01 — A named sentence can be redundant and still protected

**Origin:** 0077, production paragraph; real excerpts from one paragraph.

> DRAMAGO AI is the production environment in which film teams collaborate to build these dramas, separate from DRAMAGO Worlds, which faces the audience.
>
> DRAMAGO AI supports the production workflow.

**Decision:** In this context, the second sentence is a generic restatement candidate under R21. Confirm that it does not name a separate production capability, required disclosure or intended contrast. A name's presence does not make the sentence immune from diagnosis. If those checks establish redundancy, retain the issue even when editing is blocked.

**Minimal candidate:** Delete only the second sentence, preserving the production-environment definition, the audience-facing distinction, and the following audience experience sentence. Use `redundant_term_deletion` only if the same-name definition remains as an untouched complete-proposition anchor, no explicit verbatim lock applies, and local cohesion passes.

**Do not:** Delete the whole paragraph, remove the DRAMAGO Worlds distinction, or submit only the isolated name as retention evidence. If supports the production workflow has a distinct supplied business meaning, preserve it and record that reason instead of assuming equivalence.

**Outcome distinction:** The previous run already identified a protected R21 residual here. That is a repair-permission limitation, not a newly discovered detection miss. A new run still evaluates its own complete input.

## D02 — Same-section definitions need a proposition check

**Origin:** 0047, DRAMAGO Worlds explanatory section; real short excerpts in separate paragraphs.

> DRAMAGO Worlds is a product name; Story Worlds are the content form it carries.
>
> Because Story Worlds name a content form, they never appear as a product name. The product is DRAMAGO Worlds; the worlds it carries are Story Worlds; the first of them is DEADWOOD.

**Decision:** Compare the repeated product/content distinction under R22. Do not charge a second R26 merely because the names occur again. The later passage also includes a stronger naming restriction, the first Story World, and, in the complete paragraph, a link. Those are not automatically disposable.

**Minimal candidate:** Remove only a demonstrated repeated subunit if the surviving text keeps the naming restriction, first introduction, references and grammar. When exact safe deletion cannot satisfy those conditions, retain the finding with a localized suggestion. Do not rewrite the whole passage just to bypass protected names or markup.

**Do not:** Delete the later paragraph wholesale; silently equate a descriptive distinction with an explicit never restriction; or remove both the initial definition and a standalone FAQ definition. Whether the never restriction is a required naming statement remains a business-context question.

## D03 — Start in a viewing recommendation is an imperative

**Origin:** 0043; real shortened sequence, omitted title detail is not part of the decision.

> Start with The Queen's Taming Rules … Move to an S-tier title … Keep the linear wing for nights when deciding is off the menu.

**Decision:** Retain the understood reader as addressee. This is an ordered recommendation, not a missing-actor error under R06. Parallel verbs support the current function; they do not establish R31.

**Do not:** Insert Viewers start… as a grammar repair. It changes advice into a behavioral claim. Adding Viewers should… is also unnecessary without an independently established reading obstacle. Evaluate any figurative or evaluative phrase separately, not as evidence that the imperative lacks a subject.

## D04 — Start in reader guidance can carry navigation

**Origin:** 0077; real sentence followed by a paragraph explaining the vertical format and viewing habits.

> Start with the form, because it explains the viewing habit.

**Decision:** The sentence gives an order of explanation and states a relation. Retain when those orient the reader. No automatic R06, R16, R20 or R39 follows from Start.

**Conditional candidate:** If the actual context makes form uniquely recoverable but unnecessarily vague, consider whether an existing reference rule independently applies. An optional wording such as Start with the vertical format… is not proof that the original violated a rule.

**Do not:** Change it to Viewers start with the form because it explains the viewing habit. The source does not establish that observed behavior. Also do not remove the causal relation merely to shorten the opening.

## D05 — Watching and choosing is not automatically missing objects

**Origin:** 0047 FAQ; the full article describes watching episodes and making choices that influence the plot.

> The dramas are where an audience meets a story, by watching and choosing.

**Decision:** These verbs can be used without overt objects. In the actual context, the activities are recoverable. Do not label this a grammatical fragment or force an actor/reference rule solely because a reader can ask choosing what? A standalone FAQ can still benefit from greater specificity, but that requires a concrete obstacle or an explicitly requested style change.

**Conditional wording:** watching episodes and making choices within the story uses information already supplied. Treat it as a suggestion when no current scored rule is established, not an automatic repair or a new fact to add.

**Do not:** Promise choosing any outcome or controlling everything that happens next. Those extend the supplied choice-point capability. If context does not establish the objects, ask for clarification rather than supplying product features.

## D06 — Evenings is a style boundary, not an exclusive time rule

**Origin:** 0047; real passage contrasting interactive and linear titles.

> Eleven of them are interactive; the other four are linear, for the evenings you would rather not be asked anything.

**Decision:** Evening is an illustrative occasion, not necessarily a claim that the product works only at night. The indirect be asked anything may feel less clear than making story choices; that concern is worth calibrating. It is not automatically a literary metaphor or a material ambiguity. Do not force R15 or R09.

**Observation:** If no active rule applies, use `state: observation`, `rule: null`, `critical: false`, explaining the indirectness and current absence of a validated rule boundary. It does not deduct, authorize an edit or block acceptance. R33 is not a substitute category.

**Conditional wording for review:** for evenings when you would rather watch without making choices keeps the time example and makes the existing activity explicit. Switching evenings to times additionally broadens that example; it is a style choice to assess, not a necessary grammar correction. The original numbers remain protected.

**Still to calibrate:** When ordinary indirect wording materially increases the intended reader's effort, and what evidence would distinguish that from purposeful conversational voice. One preference in one brand article cannot define a universal penalty.

## D07 — A positive/negative sentence may make a real distinction

**Origin:** 0047, What DRAMAGO is not section.

> Short, vertical drama is one delivery shape its titles take, not a description of the business.

**Decision:** Content format versus business definition is a real distinction here. Retain under R29's misconception-correction exception. The presence of not does not establish an empty contrast.

**Conditional candidate:** If the immediately preceding sentences already express this full boundary and the final clause adds no useful emphasis, assess that repeated assertion under R21. Check the retained paragraph before suggesting removal of the negative clause. Charge only the established obstacle once.

**Do not:** Remove every negative statement, or claim that keeping the positive clause alone always preserves the distinction. Nor does the section heading make every repeated correction necessary.

## D08 — A true empty contrast remains editable

**Origin:** Synthetic contrast to D07; a routine update note with no distinct sense of update established.

> It is not just an update; it is a real update.

**Decision:** The second phrase supplies no different property or correction. R29 can apply in this context. Minimal candidate: It is an update. No additional R31 charge for the same formula.

**Preservation check:** If actual context defines real update as a specific release category, this synthetic judgment no longer applies. Do not copy its wording as a mandatory template.

## D09 — Supplying material and organizing it are different relations

**Origin:** 0047 DEADWOOD FAQ; real sentence.

> The drama supplies the worldbuilding, characters and established plot; the Story World organizes them into a place built to be entered and revisited.

**Decision:** The first clause states the source; the second states the organization of that source material. Those are distinct propositions. Do not confirm R21 merely because both mention the same world or can be shortened. Repetition of the explanation in an independently readable FAQ needs its own functional check.

**Rejected rewrite:** the Story World is a place built to be entered and revisited. It removes the explicit relation between organizing and the supplied material. Preserving the names alone is insufficient fidelity evidence.

**Conditional compression for review:** The Story World brings together the drama's worldbuilding, characters and established plot in a place audiences can enter and revisit. This illustrates the relationship that must survive; it is not a mandatory or automatically permitted patch. Without a confirmed expression obstacle, retain the original.

## D10 — FAQ repetition is protected by function, not by label

**Origin:** Synthetic pair based on the observed product/content distinction.

**A: preserve.** A definition section states that Harbor is the product and Story Spaces are the experiences within it. A later FAQ asks What is Harbor? and answers that distinction once. The FAQ supplies an independent answer; no R22 deduction merely for repeating the definition.

**B: consider R21.** In one FAQ answer: Harbor is the product name. The product is named Harbor. The second sentence repeats the same proposition and has no independent-reading benefit within the answer. Delete the second sentence only with the required name-deletion evidence and permissions. No additional R26 charge.

**C: boundary.** A later warning says Harbor must never be labeled Story Spaces in release notices. That introduces a usage restriction; do not delete it as a duplicate of the descriptive definition.

## D11 — A score of 98 does not stop a safe necessary repair

**Origin:** Synthetic complete short source with no other issues or constraints.

> The report is updated weekly. The update frequency is once per week.

**Decision:** If the second sentence has no emphasis or independent function, confirm one R21 group: 2 points, original score 98. Delete only the redundant sentence with a deletion review. After inspecting the actual revision and completing the omission check, the issue may be clear and the score 100. The score did not cause or justify the edit; the confirmed obstacle did.

**Do not:** Stop at 98 before reviewing the document, silently omit the finding, or turn the absence of other findings into a guarantee that the Skill never misses issues. If this passage were explicitly locked, keep the deduction and report the real residual instead.

## D12 — Identity protection and explicit verbatim locks differ

**Origin:** Synthetic permission contrast, otherwise identical supplied prose.

> Harbor exports reports as CSV. Harbor exports reports in CSV format.

**A: controlled deletion candidate.** Harbor is only identity-protected; the second sentence is a confirmed R21 restatement. Deleting it may qualify with `edit_mode: redundant_term_deletion`, `deletion_review.kind: restatement`, and the untouched first sentence as `retained_evidence`. A separate occurrence of Harbor without the export proposition would not qualify.

**B: suggestion only.** The caller explicitly locks every occurrence of Harbor or the second sentence verbatim. Keep it unchanged, retain the confirmed deduction and record `protected`. Do not move that phrase out of `locked_terms` or choose a different rule to bypass the lock.

**C: not redundant.** Harbor exports reports as CSV. Harbor exports invoices as PDF. The names recur but the objects and formats differ; deleting either sentence loses information. No controlled exception is justified by spelling alone.

## D13 — Direct wrapper deletion does not authorize claim deletion

**Origin:** Synthetic local deletion case, neutral short instruction and no emphasis requirement.

> It is important to note that exports require approval.

**Decision:** R16 can justify removing only It is important to note that and making the surviving sentence grammatical, using the smallest permitted patch and an actual fidelity review. The approval condition survives. If an alert at an execution point is needed, retain the framing instead.

**Do not:** Delete exports require approval, merge with a new step, or invent who approves. When exact deletion would leave incorrect capitalization or fuse words, use a permitted minimal replacement or suggest; do not enlarge the removed content to evade the guard.

## Sources and use in evaluation

- November 17 supplemental human-review Markdown and its five-category workbook summary: candidate observations, including overlapping repetition feedback; not five independent verified misses.
- November 16 revised drafts 0047, 0077 and 0043: source context for D01–D07/D09. Short excerpts above omit unrelated customer material. Reopen actual input for any live edit.
- [BBC Learning English: Imperatives](https://downloads.bbc.co.uk/worldservice/learningenglish/flatmates/episode161/fm_languagepoint_080909.pdf): imperatives need not state a subject; this grammar fact does not establish every imperative's usefulness.
- [Cambridge: watch](https://dictionary.cambridge.org/us/dictionary/english/watch) and [choose](https://dictionary.cambridge.org/us/dictionary/english/choose): both permit intransitive uses; contextual clarity still requires judgment.

To test generalization, use new customer drafts and new examples with changed contexts rather than counting these known decisions as held-out successes. See [evaluation](evaluation.md).
