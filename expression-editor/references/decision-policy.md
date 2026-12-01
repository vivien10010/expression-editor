# Decision policy — v1.3.1

## Human authority

[Human editorial authority](human-authority.md) governs a conflict with supplied human review. Retention examples below are defaults, not a veto over the editor. Implement the scoped human outcome faithfully; ask only about a genuinely missing meaning or permission. Do not generalize a local preference to all documents.

## Separate three decisions

1. Is a rule violated? Provide text, contextual function, reading impact and exception check.
2. Is an edit safe? Require recoverable meaning, permission and specific fidelity evidence.
3. Does the result meet the expression threshold? Score the actual final document independently of whether every problem was repaired.

A severe ambiguity often permits no safe edit. A score of 98 does not cancel a confirmed, necessary and safe repair. A word preference with no demonstrated obstacle is not a problem to invent in pursuit of 100. A low score requires handling, not invention. Fixed deductions and the 95/98 acceptance thresholds are unchanged; they describe the reviewed result, not how much text to inspect.

Protection is an editing constraint, not a diagnostic exemption. Establish whether the obstacle exists before deciding permission. A confirmed problem in locked wording remains a scored residual with its actual reason; a justified retention is not a residual error. Do not suppress a finding because the guard cannot apply its repair.

## Scene and preservation

Diagnosis: preserve findings, investigated objects, sample scope and uncertainty; do not verify the diagnosis. Planning: preserve suggestions versus obligations, targets, priorities and commitments; do not add tasks. Article: identify definition, procedure, comparison, table commentary, FAQ, CTA or other existing function; protect legitimate repetition and parallelism. Mixed or uncertain function means general rules only, not invented type-specific obligations.

Use supplied article-type labels when available; do not replace them with new required templates. Infer a block's existing function from its heading, wording, local sequence and intended recipient together. A heading alone cannot establish a function. When several functions coexist, retain their distinct contributions; when uncertain, use general rules conservatively. Neither a type label nor a block label automatically proves a violation or grants an exception.

Known product names, technical terms, numbers, units, limits, code, URLs and quotations remain. Quantitative values, units, scope and conditions must survive whether expressed as digits or words. This protects information, not every number-word occurrence: distinguish factual quantities, anaphoric references and editorial framing. For deletion of a factual quantity-bearing restatement, require the complete same quantitative claim in an untouched evidence passage as specified in execution.md. The guard may still reject edits involving digit tokens; do not bypass it. Explicit verbatim locks remain unchanged. Domain terminology is a specific established or locally defined concept, not any unfamiliar phrase. A system subject genuinely performs an operation and must not be replaced by a human for style. Passive voice may appropriately focus on an affected object. Words signaling probability, degree, scope and timing are separate dimensions; one cannot replace another.

Product/technical identities remain unchanged. Distinguish an identity-protected name from a caller's explicit requirement to preserve every occurrence verbatim; only the former can qualify for the narrow deletion exception below. A normal imperative can address an understood reader without an explicit subject. A verb used without an overt object is not necessarily incomplete when its construction allows that use and context supplies what matters. Check the actual reader's recovery burden; do not mechanically supply actors or objects.

Brand samples constrain register and rhythm only, not facts. A mandated phrase is protected editing material, not verified truth. Do not add attribution or disclaimers without supplied support and permission. In a planning brief, instructions to a writer can be the intended deliverable; R39 depends on audience and completion stage, not brackets or imperative mood.

## Primary-rule selection

A semantic group is one independent obstacle. Multiple labels or repeated phrases in that group do not multiply deductions. Ask whether one problem remains independently after the other is fixed. If not, count once.

- R01: antecedent identity; R04: modifier attachment; R05: allocation of quantity/period; R09: condition, negation or sequence. Show material impact; choose the most specific evidenced cause, never the highest penalty.
- R02: unique but burdensome generic recovery; R34: that obstacle specifically requires table lookup. Multiple plausible referents belong to R01.
- R07: recovering an established actor is the main obstacle. R12: one nominalized wrapper. R13: stacked abstractions. Do not charge all three for one phrase.
- R23: explicit redundant closing recap. R21: ordinary adjacent restatement. R22: repetition across paragraphs with the same function. One group is counted once; useful FAQ or recap repetition is exempt.
- R25: redundant topic phrase; R26: repetitive named entity. Do not infer SEO intent and do not add both for the same words.
- R16: local empty opening; R24: importance framing; R32: repeated paragraph framing over at least two paragraphs. One R32 group absorbs its component framing penalties. A separate unsupported ambiguity within a paragraph can still be independent.
- R29: empty contrast. R31: shape that independently obstructs reading without a legitimate parallel function. If all evidence is repeated information, use R21/R22. Mere monotony is not an obstacle.
- R14: local empty evaluation; R15: distracting metaphor; R36: promotional framing; R40: CTA wrapping. Pick the specific function of the same wrapper once.
- R41: role/speaker confusion; R42: attribution of claims. For genuinely conflicting facts, route to QC rather than deciding truth.

If primary-rule choice still changes the penalty without a clear distinction, record an uncertain candidate instead of arbitrarily selecting. Do not invent a new penalty or half-point.

## Full-document and same-section checks

Complete both the local and document reviews in [execution](execution.md), even when the original appears to score 98 or 100. Inspect the existing content in every range; do not require a paragraph-function report for every normal paragraph. At document level, compare propositions, not only identical words. For a suspected repeated definition, capability or conclusion, record:

1. The shared proposition and both locations, including the relevant headings and paragraph boundaries.
2. Each occurrence's existing function and any different actor, condition, attribution, scope, timing or unique information.
3. Whether the later occurrence makes the reader process the same assertion again without a useful local function.
4. What survives if only the redundant unit is removed, including references and transitions in its neighbors.

Within the same explanatory section, a definition followed by an equivalent capability statement is a candidate even if wording changes. R21 covers adjacent restatement within the same paragraph; R22 covers separate paragraphs; R23 covers an explicit closing recap. R26 addresses burdensome name recurrence rather than repetition of an entire proposition. Do not charge the same obstacle again under R27 or R32. If a paragraph contains a duplicated clause plus an independent fact, do not delete the paragraph as a unit.

Check exceptions at the occurrence level:

- A standalone FAQ may repeat the definition needed to answer its own question. Additional repetition inside that answer still needs review.
- Titles, introductions and headings may naturally repeat the topic or product name. Comparison items may require explicit product names to distinguish alternatives.
- A table summary or list transition may orient readers; preserve that function and compress only unnecessary packaging.
- Parallel procedure steps, safety reminders at the point of action, and summaries after long explanations may be useful.
- A real category distinction or misconception correction may require a negative clause. A repeated contrast can still be redundant in its local context, but not merely because it contains `not`.
- Supplying source material and organizing that material into another experience are different relations. Sharing the same nouns does not make the clauses synonymous.

Different articles are not one semantic repetition group. Do not score cross-document similarity under R22 or remove each article's necessary definitions to make a series look different. Optional corpus observations require an actual comparison collection and remain separate from this document's expression score.

See [decision cases](decision-cases.md) for retained imperatives, contextual object recovery, real contrasts, source/organization relations, and unsafe repetition fixes.

## Evidence maturity

Rule applicability and example maturity are separate. Existing human retention/rejected-rewrite judgments constrain edits. An unvalidated positive example cannot serve as a gold standard. R02/R04/R09/R31 require actual contextual evidence even though their scored definitions remain active. R33 is observation-only because its independent boundary is still unresolved. No positive example is mandatory to fabricate during execution.

A human editorial decision determines the requested outcome in its scope. Review the proposed wording for fidelity, not as a reason to overrule the requested change. If the explanation is grammatically inaccurate, still satisfy the editorial outcome through a faithful alternative; do not publish the inaccurate explanation as a general rule. Indirect or conversational wording is not automatically a literary metaphor under R15. Without a human requirement, an unmapped Agent candidate remains an unscored observation. With a human requirement, use `human_required` and its documented source: no invented deduction, but editing is authorized within existing protections and unresolved requirements block acceptance. Do not borrow the nearest rule or use R33 as a general style-observation category.

## Editing scope

Default automatic changes are within prose paragraphs, including sentence splitting that keeps paragraph boundaries. Prefer removing a nonfunctional wrapper, then compressing a demonstrated restatement, then clarifying already established objects or relationships. This is a preference for smaller repairs, not a requirement to delete. Use the action that preserves the original function with the least necessary change. Do not turn all prose into short commands or one repeated sentence template.

An exact inline deletion requires `deletion_review` describing unique information, function and cohesion. Removing a whole paragraph is allowed only when it contains no unique claim, necessary transition, navigation or protected structure; use kind `paragraph` and reread both neighbors. Do not merge sections, rewrite a whole document, or change list order/number, tables, heading hierarchy, code, quotes or links. These become suggestions. Changes inside protected markup remain suggestion-only in the guard.

Standard mode does not change a protected name. A redundant occurrence may be deleted only through `edit_mode: redundant_term_deletion` for a confirmed R21/R22/R23/R26 obstacle. This is deletion, never renaming or replacing a name with a pronoun. Supply `deletion_review` with kind `restatement` or `paragraph` and untouched `retained_evidence` that retains the same name and the complete proposition, not just another spelling of the name. Verify actor, action, objects, conditions, modality, attribution and scope. No patch may touch an anchor elsewhere in the run. Explicit `locked_terms`, numbers and hard-protected structures remain prohibited. When any check fails, keep the finding and suggest; do not weaken protection to force a pass. The exact fields and program restrictions are in [execution](execution.md).

Do not trim normal content to fit context. For long documents read chunks with neighboring context, keep a document-wide entity/term map and reviewed-range record, then reconcile cross-chunk groups and reread the full resulting text. Chunk scores must not be averaged. If reading cannot complete, report the actual processed range and no final score for the incomplete side.

## Recheck the actual revision

Per-edit fidelity review and final omission review answer different questions. First check each applied repair, its surviving proposition and neighboring text. Then review the complete final document, including untouched sections, for missed or newly introduced obstacles. Rescore from findings in that actual text; do not mechanically refund every edited deduction.

Prefer a fresh review context when available: supply the final text, the same rule version, actual recipient and constraints without initially giving the old score, ledger or editor's rationale. Ask for obstacles and exceptions, not approval. Reconcile all returned candidates, including justified retention. If a fresh context is unavailable, perform a distinct omission-focused reread and record `same_context`; do not call it independent verification. Coverage records prove the recorded ranges and hashes, not semantic accuracy. Missing a review is `not_run`, never a fabricated completed check.

Use the bounded pass/correction workflow in [execution](execution.md). A confirmed safe remaining repair is not skipped merely because the score meets 98. If the allowed correction round is exhausted or a specific scope/cost constraint prevents repair, record the actual residual and reason. Partial improvement is not complete resolution. An unrelated existing issue discovered during the final read must remain visible. A changed assessment on untouched text is a reassessment, not a successful edit.

## Uncertainty and status

Confirmed ambiguity: the language clearly permits competing material readings; score it even if author intention is unknown, and retain it for clarification. Uncertain candidate: evidence does not establish a violation; no deduction. Only uncertainty that prevents a material judgment blocks final scoring. Minor word preference does not block a whole document.

Critical confirmed issues always block expression acceptance regardless of score. R01/R04/R05/R06/R09/R39 are critical by rule; another confirmed scored issue may be critical only with specific material-impact evidence. A non-scoring R33 observation cannot be promoted to a critical issue.

Scores are only for a document and its revision under the same version. Raw group counts and deductions remain visible when the displayed score floors at zero. Do not compare different lengths, languages or versions as rankings; do not introduce a length correction until tested in a new version.
