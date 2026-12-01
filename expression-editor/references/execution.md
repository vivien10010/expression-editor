# Execution, review records, and output — v1.3.1

The caller supplies completed Markdown, not a form. The Agent performs diagnosis and editing and creates all records. The Python script validates locations, permissions, coverage records, and arithmetic. It does not detect expression problems or prove semantic fidelity.

## Human-reviewed requirements

Read [human editorial authority](human-authority.md) when human feedback is supplied. An issue can carry `human_decision` with `source`, `decision` (revise/retain), `scope`, and `reason`. Do not invent provenance. Human-required changes outside the fixed rubric use `human_required`; they are actionable, unscored, and remain acceptance blockers until implemented and reviewed. Human retention overrides the default issue judgment in the stated scope.

## Read → prepare → preview → review → deliver

From the skill folder, with Python 3 and no third-party dependencies:

```sh
python3 scripts/editor_guard.py /absolute/path/input.md
python3 scripts/editor_guard.py /absolute/path/input.md --prepare /absolute/path/work/ledger.json
python3 scripts/editor_guard.py /absolute/path/input.md --ledger /absolute/path/work/ledger.json --preview --out /absolute/path/work/preview-01
python3 scripts/editor_guard.py /absolute/path/input.md --ledger /absolute/path/work/ledger.json --out /absolute/path/results/run-01
```

The first command returns the version, input hash, rule/policy hashes, and exact review ranges. `--prepare` creates an incomplete ledger: no issues, no edits, all completion flags false, and empty coverage. It never supplies findings, resolved states, or review claims. The destination parent must exist; the file must not exist.

After reading the actual source, the Agent adds real findings and proposed patches. `--preview` checks patch permissions and original findings, then writes `<stem>_DRAFT.md` and `draft_manifest.json`. It does not require final assessments or post-review records yet. Its result is `DRAFT_ONLY`, with no final score; never deliver it as an accepted result.

Read that actual draft. Complete the per-edit fidelity review and the final whole-document omission review. Record the actual outcomes; a patch does not imply `clear`. Apply at most one targeted correction; if the draft changes, regenerate its manifest and review the actual final version. Update all final offsets/hashes and review any affected decisions. Rejected edits are reverted and described in `rollback_note`; do not hide remaining issues.

The final command validates the finalized ledger and writes the revised Markdown, readable report, `run_result.json`, and `review_ledger.json`. Only the first two are the normal caller-facing deliverables. Incomplete assessments can be exported with null scores and explicit incomplete status; never describe them as accepted.

Each output directory must be new and separate from the source directory. Original bytes and previous runs remain intact. Use UTF-8. Identify another encoding explicitly and create a separate converted working copy rather than guessing. Offsets are zero-based Python Unicode code-point offsets, end-exclusive, not bytes or JavaScript UTF-16 units. Preserve CRLF when locating text.

## Coverage records

`blocks` are deterministic nonblank line runs with IDs such as B0001, offsets, and hashes. They are coverage ranges, not content-function labels. Read across boundaries and inspect the full document. Empty lines have no range IDs. Reading ranges, even with hashes, are self-reported evidence of coverage, not proof of understanding.

Perform these reviews within the same Skill:

- `source_local`: local referents, actions, relationships, wording, and applicable preservation exceptions.
- `source_document`: repeated propositions/framing across ranges, paragraph function, recipient and register. A short document still receives a whole-document check; its note can explain that no cross-paragraph candidate exists.
- `final_omission`: the actual final draft, including untouched text. Prefer a fresh review context supplied with the final draft and the same rules/constraints, initially without the old score, ledger, or editing rationale. Ask it to find obstacles, not to endorse a score. Reconcile its candidates with the rules and exceptions before finalizing the ledger.

When a fresh context is unavailable, do a distinct omission-focused reread and label it `same_context`. It is a valid documented fallback, not independent verification. Never manufacture a fresh reviewer. One omission review is sufficient; do not loop until 100.

Keep all confirmed, uncertain, human-required and relevant observed candidates in the ledger. A considered candidate rejected because of a concrete preservation function can be a `clear`→`clear`, `unchanged` record with a located quote and exception reason; no deduction. Do not log every normal sentence. If a separate reviewer proposes a candidate, reconcile it explicitly as a finding, uncertainty, observation, or justified retention rather than silently dropping it.

For a repetition candidate, cite the repeated proposition and its other locations in assessment evidence, explain the current functions, and identify unique information. R21/R22/R23 and R32 are not interchangeable; one semantic obstacle is one group. Preserve independent FAQ comprehension, legitimate recommendations/imperatives, real contrasts, and source/organization relationships. See [decision cases](decision-cases.md).

## Ledger fields

Top level:

- `version`: exactly `1.3.1`.
- `source_sha256`: hash of the unchanged original snapshot.
- `rules_sha256`, `policy_sha256`: current values from the script. They bind the registry and loaded execution/decision materials. A mismatch requires reloading and reassessing against the current version, not copying a new hash to bypass it.
- `scenario`: diagnosis / article / planning / unknown.
- `language`: actual language. Existing type/reader/brand context goes into `scope_note`; do not request a new planning form.
- `source_complete`, `final_complete`: true only after the corresponding complete evaluation. Scores for incomplete stages are null.
- `scope_note`: actual scope, recipient, supplied constraints, and relevant limitations.
- `semantic_review_complete`: true only after reviewing all patches and their context.
- `protected_terms`: known names/UI/technical labels whose identity must remain. Ordinary replacement cannot touch them. The controlled deletion exception below applies only to redundant occurrences, not renaming.
- `locked_terms`: exact strings explicitly required to remain verbatim, including every occurrence. They cannot be removed through the controlled exception. Never move a caller-locked phrase into the weaker list to allow an edit.
- `issues`, `edits`: arrays; empty arrays are valid after a real review.
- `reviews`: the three records specified below.
- `rollback_note`: actual failed/reverted patches and remaining suggestions, or a truthful statement that none occurred.

Each `reviews` entry (`source_local`, `source_document`, `final_omission`):

```json
{
  "text_sha256": "hash-of-the-text-actually-reviewed",
  "covered_blocks": ["B0001", "B0002"],
  "reviewer": "actual agent or reviewer identity",
  "note": "what was checked and how relevant candidates were reconciled"
}
```

`final_omission` additionally has `method`: `fresh_context` / `same_context` / `not_run`. A complete final assessment cannot use `not_run`. Complete source evaluation requires full coverage in both source reviews; complete final evaluation requires full final coverage. Missing/duplicate/invalid block IDs or stale text hashes fail validation. Populate coverage only after review, never auto-mark it when creating a manifest.

## Issue records

- `id`: stable, e.g. I001, retained across original/final assessments.
- `group`: unique semantic-obstacle identifier; repeated feedback about the same obstacle is one record.
- `before`, `after`: assessment objects against the actual original/final text.
- `change`: `edited` / `unchanged` / `reassessment` / `new`.
- `explanation`: specific outcome, what remains, and reasons for any classification change.
- `unresolved_reason`: required for final `confirmed`, `uncertain` or `human_required`: `protected`, `meaning_unclear`, `permission`, `failed_review`, or `optional_effort`. Explain the concrete reason in `explanation`. Reaching 98 alone is not a reason to skip a necessary, safe edit. `optional_effort` requires an actual cost/benefit or caller-scope reason.
- `post_review`: required for every edited issue when final evaluation is complete, even if only partially repaired.

Assessment objects:

- `state`: `confirmed` / `clear` / `uncertain` / `observation` / `human_required`. The last requires a genuine `human_decision` with decision `revise`, no rule and no invented deduction.
- `rule`: R01…R42, or null for `clear` and `human_required`. An unmapped style/standard observation may also use null, with state `observation` and critical false; it cannot score, authorize an edit, or substitute for a confirmed rule. R27/R33 retain their specific observation-only purposes and are never critical.
- `start`, `quote`: exact location and excerpt for that stage. A removed or previously absent issue can use null/empty only when `clear`; non-clear entries always need a located quote.
- `evidence`: actual obstacle, supported readings where relevant, or why the issue is gone. For repetition, locate the other occurrences here too.
- `exception_check`: the specific occurrence-level function checked, not a blanket “this is a FAQ/blog/product definition.”
- `critical`: boolean. Registry-critical rules remain critical. An uncertain critical flag means missing evidence prevents a material decision, not an aesthetic preference.

An edited issue's `post_review`:

```json
{
  "final_sha256": "hash-of-the-actual-final-draft",
  "original_obstacle": "the actual problem being repaired",
  "result_reason": "why it disappeared, partly remains, or remains uncertain",
  "preservation_check": "specific relationships/conditions retained and any new problem checked",
  "context": {"start": 0, "quote": "an exact passage from the final draft including relevant context"}
}
```

For a wholly empty final document, `context` is null with an explanation of why all deleted content was removable. A deletion otherwise needs a retained neighboring or destination passage. The program checks presence and references, not the truth of the review. Do not copy boilerplate across fields or mark every patch `clear`. The helper never generates post-review conclusions.

A `reassessment` is a corrected judgment without a linked edit, not a repaired problem. A newly discovered issue in final text must be recorded as `new`, with an absent/clear before stage, and is not retroactively invented as an original deduction. A neighboring edit resolving a problem must be linked through the actual affected passage; do not invent an unrelated patch link.

## Patch records and deletion permissions

Each patch has `start`, `end`, `before`, `after`, `issue_ids`, `reason`, and `fidelity`. Positions refer to the original snapshot; patches apply from the end backward. Each must address a confirmed original issue or documented human-required change and overlap its quoted span. Existing numeric, structural, name and fidelity protections still apply. Use the smallest span; do not enlarge a deletion merely to get around a program limitation.

`fidelity` requires specific text under:

- `actor_action_object`
- `conditions_negation`
- `modality_scope_degree`
- `attribution_unique_information`
- `local_cohesion`

Explain which original relationship remains. “Not involved” is appropriate when specific and true; repeated universal “all preserved” text is not evidence. Numbers/units, meaning, conditions, uncertainty, source status and actor must not change. Standard changes cannot touch protected names/markup or change newline count.

Preserve quantitative meaning in both digit and written forms: value, unit, scope, timing, and conditions. Do not turn that requirement into a blanket lock on every number word. Distinguish factual quantities (eleven titles), anaphoric references (the two / the other one), and editorial framing (Each answer is one paragraph). Anaphoric or editorial wording is judged by its actual function; do not delete it when it carries necessary information. A restatement carrying a factual quantity can be deleted only if its complete quantitative claim survives in an untouched passage: cite that passage in `retained_evidence` and explain equivalence in `deletion_review.unique_information`. The script validates these references but cannot establish quantitative equivalence. Its digit-token check is an additional conservative restriction; if it rejects a safe-looking deletion, suggest instead. Do not bypass it or treat the lack of a digit match as evidence of permission. Explicit verbatim locks remain absolute.

For any exact deletion (`after: ""`), add:

```json
{
  "deletion_review": {
    "kind": "wrapper",
    "unique_information": "what the deleted words do and why no unique information is lost",
    "function": "why warning, navigation, definition or independent-reading functions remain",
    "cohesion": "why neighboring text remains grammatical and connected"
  }
}
```

`kind` is `wrapper` / `restatement` / `paragraph`. Inline wrapper/restatement deletion cannot cross a line. Paragraph deletion must follow true blank-line paragraph boundaries and have no unique function. Numeric tokens and hard-protected structures remain protected. Whitespace-only replacements and deletion that fuses adjacent words are rejected. The old `whole_paragraph_removal` flag alone is insufficient in v1.3.1.

### Controlled deletion of a redundant name occurrence

Use `edit_mode: "redundant_term_deletion"` only when all conditions hold:

1. The source issue is confirmed under R21/R22/R23/R26, not merely repeated spelling.
2. The patch deletes a complete redundant occurrence/span; it does not replace or rename a term.
3. No locked term, code, link, table, heading, quotation, protected markup or numeric token is touched.
4. `deletion_review` has kind `restatement` or `paragraph` and explains retention of the proposition, not just the entity name.
5. `retained_evidence` is a nonempty list of exact original `{start, quote}` passages containing the same name and retaining the complete relevant proposition. These passages are untouched by every patch in the run.
6. The Agent verifies the same actor, action, condition, source, modality, and scope. Another occurrence of the name by itself is insufficient. If equivalence is unclear, keep the confirmed issue and suggest instead.
7. Final context passes the actual post-review.

The script verifies complete name spans, protected objects and the existence/survival of the anchors. It cannot establish semantic equivalence. An explicit caller restriction overrides this default exception. Standard mode remains the default and rejects name-touching edits.

## Output and scoring

The fixed rule amounts and 95/98 thresholds remain. Complete detection precedes scoring; no score ends discovery. Carry forward confirmed residual deductions, including blocked edits. Never compute final score by mechanically refunding points for each patch.

Expression assessment: `达标` / `未达标` / `未完成评估`. Complete score ≥95 with no critical unresolved issue and no pending human-required change is accepted; ≥98 is preferred. Critical uncertainty can make a score unavailable.

Processing: `无需修改` / `本轮已确认问题全部解决` / `仍有残留` / `未完成处理`. Observations are separately reported, not errors. Justified retention is a clear assessment, not a blocked confirmed issue. A document can be accepted while having confirmed noncritical residuals or minor uncertain candidates.

Report human_required_count, human_resolved_count and human_pending_count separately from scored findings. A human-confirmed scored issue appears on both axes, so do not sum them as independent defects. A score of 100 with human_pending_count > 0 is not accepted. Resolution is Agent-checked implementation unless the revised wording has actually been human-reviewed.

Use one finalized ledger for the readable report and all counts. Include review method and residual reasons. Keep raw deduction totals even above 100. Report scores for each complete stage independently; comparison is incomplete if either stage is incomplete. An observation in the readable report must also be an observation in the ledger, not an uncounted appendix.

The final output directory also contains `review_ledger.json` so the actual decisions can be inspected and reproduced. Do not mix review notes into revised content. Program checks, semantic review, and independent human evaluation are distinct; neither a 100 nor a completed coverage manifest proves zero omissions.

## Runtime fallback

If Python cannot run, perform the same review and return the two Markdown deliverables with explicit arithmetic and limitations. State which automatic checks were not executed. Do not claim an independently reviewed result unless such a review actually occurred. The caller still does not fill an internal JSON form.
