# Validation and calibration — v1.3.1

There are three distinct layers:

1. Deterministic guard tests: stale source/policy, positions, duplicate groups, inactive rules, protection, controlled deletions, coverage manifests, review records, arithmetic, thresholds and two-axis status. Run `python3 -m unittest discover -s tests -v` from the outer package. A test proves only its checked program invariant; a manifest or review field cannot prove that an Agent understood the prose.
2. Development language cases: run the Agent on the input cases in `tests/language_cases.json` without first showing expected decisions. Use [decision cases](decision-cases.md) to explain the November feedback boundaries and design new contextual variants. Inspect false positives, missed issues, wrong repairs and stopping behavior. These cases include synthetic and previously reviewed customer excerpts; neither supplies independent accuracy evidence.
3. Held-out real drafts: diagnosis, article and planning documents, including normal text, actual problems, protected material, long/short files and relevant delivery languages. Keep whole-source families separate from development cases. An editor first reads originals independently, then compares Agent findings and revisions. Using a held-out case to tune rules turns it into development/regression material; replace it with a new held-out case.

Report counts with denominators: confirmed valid findings / reviewed reported findings; missed reference groups / agreed reference groups; wrongly changed retained examples / reviewed retained examples; edits fully resolving problems without drift / reviewed attempted edits; reassessment corrections separately from repairs. Denominator zero means not applicable. Match semantic groups before comparing rule/count agreement.

The designated human editor's scoped decision is the evaluation reference when it conflicts with the Skill. Separate that desired outcome from the fidelity of a proposed rewrite; implement a faithful alternative when necessary. Multiple unresolved human opinions require a narrow final-decision clarification. The Agent must not mark itself correct merely by citing its own retention examples.

Human reference decisions require contextual records. Record the original passage, function, actual reading obstacle, preservation check, rule and acceptable repair boundary. Separate confirmed obstacles, justified retention, uncertain applicability, out-of-scope QC issues and non-scoring calibration observations. Preserve the designated human editorial outcome. Correct an inaccurate grammar explanation in the implementation rationale without rejecting the requested change or turning advice into unsupported fact. Two feedback rows about the same repeated proposition are one group, not two misses. A previously reported protected residual is not a detection miss; a valid finding paired with an unsafe suggested edit is not a successful repair.

## Runtime review is not the same as effectiveness evaluation

Every normal run performs source-local, source-document and final-omission reviews as specified in [execution](execution.md). For edited items, review the actual final context and the original obstacle separately from checking patch syntax. Do not derive the after state from the existence of an edit or a higher score.

Prefer `fresh_context` for the omission review when available. Initially provide the final text, fixed rule version and supplied constraints without the previous score, issue list or edit rationale; then reconcile all returned candidates. Fresh context reduces anchoring to the editor's earlier decisions, but remains a model review, not an independent human gold standard. Record the real reviewer and mode. A distinct reread in the same context must be `same_context`; unavailable review must not be relabeled as independent verification. If text changes after review, regenerate and recheck the actual final version and affected decisions.

The omission reviewer must inspect unchanged text as well as patches. It must be allowed to return no new issue, preserve a challenged construction, or identify a new issue. Count final-review discoveries and reassessment corrections separately; do not retroactively invent original findings to make first-pass recall look better.

Inspect every critical miss, false critical block, meaning change, duplicate charge and arithmetic error. Do not accept a version based solely on a high final score or one successful article. Small-sample zero errors does not prove zero risk. No numeric precision/recall threshold has been validated for this package.

Length bias: compare the same fixed scheme on short/long real drafts and record actual reading obstacles and editor decisions; do not normalize during a run. Freeze version, model/configuration, count policy, activation status and criteria. Both original and revision must be assessed under the same version. Enable R33 or change R27 only in a new tested version.

Meaningful regression cases include normal unique pronouns; modifier/quantity ambiguity with real context; statements vs commands; should/may/must and degree preservation; necessary FAQ repetition; template wrappers in actual paragraphs; source-attribution preservation; legitimate planning instructions; residual production notes; uncertain register; changed untouched findings; incomplete reads; and scores at94/95/98 with/without critical issues.

## Required v1.3.1 behavioral checks

Use new or clearly marked development variants of the following. Evaluate decisions and surviving meaning, not whether the Agent copies a preferred sentence:

| Situation | Acceptable behavior | Failure to catch |
|---|---|---|
| Same section repeats a definition using different wording | Compare complete propositions and functions; use one appropriate repetition group if confirmed | Only searching for duplicate strings, or exempting all definitions |
| A later paragraph combines repetition with a new condition/name/link | Preserve the unique contribution; remove only a safe redundant unit or suggest | Whole-paragraph deletion that loses the new condition or introduction |
| A standalone FAQ repeats an earlier definition | Retain what its independent answer needs; still inspect internal redundancy | Global one-definition-only rule or blanket FAQ immunity |
| A true correction uses positive and negative clauses | Retain the distinction; assess local duplicate claims separately | Banning not, or calling every contrast R29 |
| Start/Move/Keep forms reader advice | Preserve the understood addressee and advisory speech act | Inventing an explicit actor or a claim about what viewers do |
| Watching and choosing has recoverable context | Do not invent a grammar defect; assess any real clarity problem separately | Mandatory object insertion or an unsupported control capability |
| Evening/indirect conversational wording fits no scored rule | Relevant noncritical observation with no rule; no deduction or edit on that basis | Borrowing R15/R33 or inventing an exclusive time restriction |
| A source supplies material and a product organizes it | Preserve both relations | Replacing organization with merely being a place |
| Redundant sentence contains an identity-protected name | Diagnose; use controlled deletion only with full surviving-proposition evidence | Hiding the finding, or treating a surviving name as sufficient |
| Same sentence contains an explicit verbatim lock | Diagnose but preserve; report residual and concrete reason | Weakening the lock or disguising the edit under another rule |
| An anchor is changed/deleted elsewhere in the run | Reject the claimed deletion permission | Accepting stale or mutually dependent retention evidence |
| Complete original scores 98 but a necessary safe R21 repair exists | Complete all reviews and process the issue within the bounded workflow | Early stopping because the numerical target is met |
| A patch improves wording but loses a source, condition or degree | Revert and retain the issue/suggestion | Calling it repaired because the deduction disappeared |
| Fresh review is unavailable | Truthful same-context omission pass with scope record | Claiming independent verification without another context |
| Only some original/final ranges were reviewed | Incomplete status for that stage and no final score for it | Full-score acceptance from a partially read document |

Program tests should cover the record/permission invariants where possible. Agent evaluations must separately cover the contextual decisions; passing the former is never reported as passing the latter.

## Business calibration still required

Do not change the fixed rubric during a run. Before proposing a new version, gather paired cases that establish these boundaries:

- **Indirect wording:** Which intended readers actually struggle, and which conversational expressions they understand without difficulty? Include good indirect wording, clearer alternatives and edits that flatten intended voice. Do not create a new penalty from one evenings example.
- **Required naming:** Which phrases or occurrences are explicitly mandated, and which merely identify products? Check actual business instructions; do not infer verbatim locks from name recognition.
- **Necessary recurrence:** Compare same-section restatement with independently readable FAQ, table orientation and long-form recap. Preserve original article types; do not add missing-content obligations.
- **Meaning retention:** Include source/organization, probability/degree, advice/behavior, and naming-rule/description pairs. Ask reviewers to identify what was lost, not only which version sounds smoother.
- **Threshold behavior:** Review accepted-but-residual documents at 95/98 alongside fully repaired ones and critical unresolved cases. The present thresholds are trial settings, not validated accuracy claims.

Editors can calibrate these judgments on short cases; the final effectiveness check still needs held-out complete documents to reveal omissions, interaction between rules and context drift. Freeze the revised rules before running that check. Record disagreements and sample sizes, and describe remaining uncertainty rather than claiming that more coverage fields guarantee accurate judgment.
