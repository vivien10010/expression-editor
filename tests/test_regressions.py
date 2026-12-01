"""v1.3 guard contracts using synthetic structural fixtures only.

These tests exercise record integrity, not the truth of language judgments.
The semantic-limit test deliberately shows why retained names are insufficient
to prove two propositions equivalent; it is NOT a passed customer-language case.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_guard import (ROOT, SYNTHETIC, assessment, attach_fixture_reviews,
                        g, issue, ledger, patch)


def deletion_fixture(source, removed, *, rule='R16', mode='standard',
                     terms=(), locked=(), retained=None, kind='wrapper'):
    start=source.index(removed)
    finding=issue(removed,rule,after='')
    finding['before']['start']=start
    edit=patch(removed,'')
    edit.update(start=start,end=start+len(removed),edit_mode=mode,
                deletion_review={
                    'kind':kind,
                    'unique_information':SYNTHETIC+' Fixture claims no unique information.',
                    'function':SYNTHETIC+' Fixture function assessment.',
                    'cohesion':SYNTHETIC+' Fixture connection assessment.'})
    if retained is not None:
        edit['retained_evidence']=[dict(start=source.index(retained),quote=retained)]
    result=ledger(source,[finding],[edit])
    result.update(protected_terms=list(terms),locked_terms=list(locked))
    return result


class ReviewContractTests(unittest.TestCase):
    def setUp(self):
        self.source='Alpha explains the task.\n\nBeta states the boundary.'
        self.clean=ledger(self.source)

    def test_old_true_flags_do_not_replace_reviews(self):
        self.clean.pop('reviews')
        with self.assertRaisesRegex(ValueError,'Review records required'):
            g.validate(self.source,self.clean)

    def test_missing_package_hash_is_rejected(self):
        for key in ('rules_sha256','policy_sha256'):
            bad=copy.deepcopy(self.clean);bad.pop(key)
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,key):
                g.validate(self.source,bad)

    def test_stale_package_hash_is_rejected(self):
        for key in ('rules_sha256','policy_sha256'):
            bad=copy.deepcopy(self.clean);bad[key]='0'*64
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,key):
                g.validate(self.source,bad)

    def test_each_review_must_cover_whole_corresponding_text(self):
        for name in ('source_local','source_document','final_omission'):
            bad=copy.deepcopy(self.clean)
            bad['reviews'][name]['covered_blocks'].pop()
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,name+' incomplete coverage'):
                g.validate(self.source,bad)

    def test_each_review_needs_current_text_hash(self):
        for name in ('source_local','source_document','final_omission'):
            bad=copy.deepcopy(self.clean);bad['reviews'][name]['text_sha256']='stale'
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,'review hash mismatch'):
                g.validate(self.source,bad)

    def test_missing_coverage_or_duplicate_or_unknown_block(self):
        for replacement in (None,['B0001','B0001'],['B0001','B0999']):
            bad=copy.deepcopy(self.clean);bad['reviews']['source_local']['covered_blocks']=replacement
            with self.subTest(replacement=replacement),self.assertRaisesRegex(ValueError,'covered_blocks|coverage'):
                g.validate(self.source,bad)

    def test_missing_review_and_empty_scope_rejected(self):
        for name in ('source_local','source_document','final_omission'):
            bad=copy.deepcopy(self.clean);bad['reviews'].pop(name)
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,'review required'):
                g.validate(self.source,bad)
        bad=copy.deepcopy(self.clean);bad['scope_note']=' '
        with self.assertRaisesRegex(ValueError,'Scope note'):
            g.validate(self.source,bad)

    def test_incomplete_coverage_can_be_reported_without_complete_score(self):
        self.clean['source_complete']=self.clean['final_complete']=False
        for rec in self.clean['reviews'].values():rec['covered_blocks']=[]
        self.clean['reviews']['final_omission']['method']='not_run'
        _,result=g.validate(self.source,self.clean)
        self.assertIsNone(result['original_score']);self.assertIsNone(result['final_score'])
        self.assertEqual(result['assessment'],'未完成评估')

    def test_final_cannot_claim_not_run(self):
        self.clean['reviews']['final_omission']['method']='not_run'
        with self.assertRaisesRegex(ValueError,'Final omission review not run'):
            g.validate(self.source,self.clean)

    def test_manifest_tracks_unicode_crlf_nonblank_runs(self):
        text='甲\r\n乙\r\n\r\n第三段\r\n'
        manifest=g.manifest(text)
        self.assertEqual(manifest['characters'],len(text))
        self.assertEqual(manifest['text_sha256'],g.sha(text))
        self.assertEqual([text[b['start']:b['end']] for b in manifest['blocks']],['甲\r\n乙\r\n','第三段\r\n'])
        self.assertEqual([b['id'] for b in manifest['blocks']],['B0001','B0002'])

    def test_edited_issue_requires_explicit_post_review(self):
        source='This is a fixture.';new='This is the fixture.'
        data=ledger(source,[issue(source,after=new)],[patch(source,new)])
        data['issues'][0].pop('post_review')
        with self.assertRaisesRegex(ValueError,'explicit post_review'):
            g.validate(source,data)

    def test_post_review_hash_and_context_must_match_final(self):
        source='This is a fixture.';new='This is the fixture.'
        data=ledger(source,[issue(source,after=new)],[patch(source,new)])
        for key,value in [('final_sha256',g.sha(source)),('context',dict(start=0,quote=source)),('result_reason','')]:
            bad=copy.deepcopy(data);bad['issues'][0]['post_review'][key]=value
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'Post-review'):
                g.validate(source,bad)

    def test_final_coverage_uses_revised_blocks_not_source_blocks(self):
        source='Keep first.\n\nRemove this.\n\nKeep last.'
        data=deletion_fixture(source,'Remove this.',kind='paragraph')
        data['reviews']['final_omission']['covered_blocks']=[b['id'] for b in g.blocks(source)]
        with self.assertRaisesRegex(ValueError,'final_omission invalid/duplicate coverage'):
            g.validate(source,data)

    def test_nonobject_fidelity_is_rejected_with_validation_error(self):
        source='A fixture sentence.';new='The fixture sentence.'
        data=ledger(source,[issue(source,after=new)],[patch(source,new)])
        data['edits'][0]['fidelity']=None
        with self.assertRaises(ValueError):g.validate(source,data)

    def test_compact_report_does_not_dump_block_ids(self):
        _,result=g.validate(self.source,self.clean)
        rendered=g.report(self.clean,result)
        self.assertIn('source_local',rendered)
        self.assertIn('2 个范围',rendered)
        self.assertNotIn('B0001',rendered)
        self.assertEqual(self.clean['reviews']['source_local']['covered_blocks'],['B0001','B0002'])

    def test_residual_confirmed_and_uncertain_need_reason(self):
        for state in ('confirmed','uncertain'):
            finding=issue(self.source,'R10',self.source,state,change='unchanged')
            finding['before']['state']=state
            data=ledger(self.source,[finding]);finding.pop('unresolved_reason')
            with self.subTest(state=state),self.assertRaisesRegex(ValueError,'unresolved_reason'):
                g.validate(self.source,data)


class CliContractTests(unittest.TestCase):
    def test_nonobject_ledger_has_controlled_cli_error(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);src=base/'input.md';lp=base/'ledger.json'
            src.write_text('Synthetic text.');lp.write_text('[]')
            cmd=[sys.executable,str(ROOT/'expression-editor/scripts/editor_guard.py'),str(src),'--ledger',str(lp),'--out',str(base/'run')]
            run=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(run.returncode,2,run.stderr)
            self.assertIn('Validation failed:',run.stderr)
            self.assertNotIn('Traceback',run.stderr)

    def test_prepare_does_not_invent_review_or_findings(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);src=base/'input.md';out=base/'prepared.json'
            src.write_text('Synthetic paragraph.\n\nAnother synthetic paragraph.')
            cmd=[sys.executable,str(ROOT/'expression-editor/scripts/editor_guard.py'),str(src),'--prepare',str(out)]
            run=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            data=json.loads(out.read_text());response=json.loads(run.stdout)
            self.assertEqual(response['status'],'NOT_REVIEWED')
            for flag in ('source_complete','final_complete','semantic_review_complete'):
                self.assertIs(data[flag],False)
            self.assertEqual(data['issues'],[]);self.assertEqual(data['edits'],[])
            for rec in data['reviews'].values():
                self.assertEqual(rec['covered_blocks'],[]);self.assertEqual(rec['reviewer'],'')
            self.assertEqual(data['reviews']['final_omission']['method'],'not_run')
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)

    def test_preview_never_scores_or_populates_post_review(self):
        source='A fixture sentence.';new='The fixture sentence.'
        data=ledger(source,[issue(source,after=new)],[patch(source,new)])
        data['issues'][0].pop('after');data['issues'][0].pop('post_review')
        data.pop('reviews')
        data['final_complete']=data['semantic_review_complete']=False
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);src=base/'input.md';lp=base/'ledger.json';out=base/'preview'
            src.write_text(source);lp.write_text(json.dumps(data));before=lp.read_bytes()
            cmd=[sys.executable,str(ROOT/'expression-editor/scripts/editor_guard.py'),str(src),'--ledger',str(lp),'--out',str(out),'--preview']
            run=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            result=json.loads(run.stdout)
            self.assertEqual(result['status'],'DRAFT_ONLY');self.assertIsNone(result['final_score'])
            self.assertEqual(set(p.name for p in out.iterdir()),{'input_DRAFT.md','draft_manifest.json'})
            self.assertEqual((out/'input_DRAFT.md').read_text(),new)
            self.assertEqual(lp.read_bytes(),before);self.assertEqual(src.read_text(),source)


class ControlledDeletionTests(unittest.TestCase):
    def test_inline_wrapper_deletion_allowed_with_review(self):
        source='Wrapper: The result remains.'
        data=deletion_fixture(source,'Wrapper: ')
        final,result=g.validate(source,data)
        self.assertEqual(final,'The result remains.');self.assertEqual(result['edited_issues_resolved'],1)

    def test_inline_deletion_requires_review_and_all_fields(self):
        source='Wrapper: The result remains.'
        for field in (None,'unique_information','function','cohesion'):
            data=deletion_fixture(source,'Wrapper: ')
            if field is None:data['edits'][0].pop('deletion_review')
            else:data['edits'][0]['deletion_review'].pop(field)
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'Deletion'):
                g.validate(source,data)

    def test_inline_deletion_cannot_cross_lines(self):
        source='Wrapper\nThe result remains.'
        data=deletion_fixture(source,'Wrapper\n')
        with self.assertRaisesRegex(ValueError,'Inline deletion cannot cross lines'):
            g.validate(source,data)

    def test_inline_deletion_cannot_fuse_word_tokens(self):
        for source,removed in [('alpha--beta','--'),('甲--乙','--')]:
            data=deletion_fixture(source,removed)
            with self.subTest(source=source),self.assertRaisesRegex(ValueError,'joins word tokens'):
                g.validate(source,data)

    def test_adjacent_deletions_cannot_collectively_fuse_words(self):
        source='alpha !! beta'
        finding=issue(source,'R16',after='')
        first=deletion_fixture(source,' !!')['edits'][0]
        second=deletion_fixture(source,' ',kind='wrapper')['edits'][0]
        second.update(start=8,end=9)
        data=ledger(source,[finding],[first,second])
        with self.assertRaisesRegex(ValueError,'joins? word tokens'):
            g.validate(source,data)

    def test_whitespace_replacement_cannot_bypass_deletion_contract(self):
        source='Wrapper: The result remains.';data=deletion_fixture(source,'Wrapper: ')
        data['edits'][0]['after']=' '
        with self.assertRaisesRegex(ValueError,'empty string, not whitespace'):
            g.apply_edits(source,data)

    def test_paragraph_deletion_uses_blank_line_boundaries(self):
        source='First paragraph.\n\nRepeated paragraph.\n\nLast paragraph.'
        data=deletion_fixture(source,'Repeated paragraph.',kind='paragraph')
        final,_=g.validate(source,data)
        self.assertNotIn('Repeated paragraph.',final)
        source='First line.\nRepeated paragraph.\nLast line.'
        data=deletion_fixture(source,'Repeated paragraph.',kind='paragraph')
        with self.assertRaisesRegex(ValueError,'Whole paragraph bounds'):
            g.validate(source,data)

    def redundant(self,rule='R21'):
        src='BRAND guides makers. BRAND guides makers.'
        return src,deletion_fixture(src,' BRAND guides makers.',rule=rule,
            mode='redundant_term_deletion',terms=['BRAND'],retained='BRAND guides makers.',kind='restatement')

    def test_term_deletion_requires_controlled_mode(self):
        src,data=self.redundant();data['edits'][0]['edit_mode']='standard'
        with self.assertRaisesRegex(ValueError,'protected markup/content'):
            g.validate(src,data)

    def test_allowed_repetition_rules_can_delete_redundant_occurrence(self):
        for rule in ('R21','R22','R23','R26'):
            src,data=self.redundant(rule)
            with self.subTest(rule=rule):
                final,result=g.validate(src,data)
                self.assertEqual(final,'BRAND guides makers.')
                self.assertEqual(result['final_deductions'],0)

    def test_unrelated_rule_cannot_authorize_term_deletion(self):
        src,data=self.redundant('R12')
        with self.assertRaisesRegex(ValueError,'repetition rule'):
            g.validate(src,data)

    def test_term_deletion_is_exact_deletion_only(self):
        src,data=self.redundant();data['edits'][0]['after']=' Generic rewrite.'
        with self.assertRaisesRegex(ValueError,'exact deletion'):
            g.apply_edits(src,data)

    def test_term_deletion_needs_retained_evidence(self):
        src,data=self.redundant();data['edits'][0].pop('retained_evidence')
        with self.assertRaisesRegex(ValueError,'Retained proposition evidence'):
            g.validate(src,data)

    def test_standard_deletion_accepts_untouched_spelled_quantity_anchor(self):
        # Synthetic contract only: the Agent, not this guard, must establish
        # that the quantity fact and its scope are the same in both passages.
        src='The set contains two tools. The set contains two tools.'
        data=deletion_fixture(src,' The set contains two tools.',rule='R21',
            retained='The set contains two tools.',kind='restatement')
        final,result=g.validate(src,data)
        self.assertEqual(final,'The set contains two tools.')
        self.assertEqual(result['edited_issues_resolved'],1)
        self.assertEqual(data['edits'][0]['edit_mode'],'standard')

    def test_standard_deletion_rejects_empty_or_wrong_anchor(self):
        src='The set contains two tools. The set contains two tools.'
        for evidence in ([],[dict(start=1,quote='The set contains two tools.')],
                         [dict(start=0,quote='The set contains three tools.')]):
            data=deletion_fixture(src,' The set contains two tools.',rule='R21',
                retained='The set contains two tools.',kind='restatement')
            data['edits'][0]['retained_evidence']=evidence
            with self.subTest(evidence=evidence),self.assertRaisesRegex(ValueError,'Retained'):
                g.validate(src,data)

    def test_standard_deletion_rejects_anchor_changed_by_another_patch(self):
        src='The set contains two tools. The set contains two tools.'
        data=deletion_fixture(src,' The set contains two tools.',rule='R21',
            retained='The set contains two tools.',kind='restatement')
        start=src.index('contains')
        edit=patch('contains','includes')
        edit.update(start=start,end=start+len('contains'),issue_ids=['I002'])
        finding=issue('contains','R10','includes',ident='I002')
        finding['before']['start']=finding['after']['start']=start
        data['edits'].append(edit);data['issues'].append(finding)
        attach_fixture_reviews(src,data)
        with self.assertRaisesRegex(ValueError,'Retained evidence is edited'):
            g.validate(src,data)

    def test_retained_evidence_must_contain_deleted_name(self):
        src,data=self.redundant()
        data['edits'][0]['retained_evidence']=[dict(start=src.index('guides makers.'),quote='guides makers.')]
        with self.assertRaisesRegex(ValueError,'Deleted term is missing'):
            g.validate(src,data)

    def test_same_name_elsewhere_does_not_allow_editing_retained_anchor(self):
        src,data=self.redundant()
        old='guides';new='helps';start=src.index(old)
        edit=patch(old,new);edit.update(start=start,end=start+len(old),issue_ids=['I002'])
        finding=issue(old,'R10',new,ident='I002')
        finding['before']['start']=finding['after']['start']=start
        data['edits'].append(edit);data['issues'].append(finding)
        attach_fixture_reviews(src,data)
        with self.assertRaisesRegex(ValueError,'Retained evidence is edited'):
            g.validate(src,data)

    def test_locked_term_is_not_relaxed(self):
        src,data=self.redundant();data['locked_terms']=['BRAND']
        with self.assertRaisesRegex(ValueError,'locked content'):
            g.validate(src,data)

    def test_markup_is_not_relaxed(self):
        src='BRAND guides makers.\n\n> BRAND guides makers.'
        data=deletion_fixture(src,'> BRAND guides makers.',rule='R21',mode='redundant_term_deletion',terms=['BRAND'],retained='BRAND guides makers.',kind='paragraph')
        with self.assertRaisesRegex(ValueError,'protected markup'):
            g.validate(src,data)

    def test_numbers_are_not_relaxed(self):
        src='BRAND guides makers. BRAND has 2 modes.'
        data=deletion_fixture(src,' BRAND has 2 modes.',rule='R21',mode='redundant_term_deletion',terms=['BRAND'],retained='BRAND guides makers.',kind='restatement')
        with self.assertRaisesRegex(ValueError,'numeric tokens'):
            g.validate(src,data)

    def test_partial_name_deletion_is_rejected(self):
        src='BRAND guides makers. BRAND helps builders.'
        data=deletion_fixture(src,'RAND',rule='R21',mode='redundant_term_deletion',terms=['BRAND'],retained='BRAND helps builders.',kind='restatement')
        with self.assertRaisesRegex(ValueError,'whole occurrences'):
            g.apply_edits(src,data)

    def test_same_name_different_fact_requires_semantic_judgment_not_guard(self):
        """Structural acceptance MUST NOT be sold as semantic deletion safety.

        This deliberately false fixture declares a unique fact redundant. The
        program cannot establish proposition equivalence from repeated BRAND.
        It must disclose that boundary rather than claim semantic verification.
        """
        src='BRAND sells tools. BRAND supports refunds.'
        data=deletion_fixture(src,' BRAND supports refunds.',rule='R21',mode='redundant_term_deletion',terms=['BRAND'],retained='BRAND sells tools.',kind='restatement')
        data['issues'][0]['post_review']['preservation_check']=SYNTHETIC+' Deliberately false semantic declaration used to demonstrate the validator limit.'
        final,result=g.validate(src,data)
        self.assertNotIn('refunds',final)
        self.assertIn('脚本仅验证记录',g.report(data,result))
        self.assertIn('Synthetic structural test',g.report(data,result))


class ObservationContractTests(unittest.TestCase):
    def observation(self,rule='R33'):
        src='An intentionally synthetic style observation.'
        finding=issue(src,rule,src,'observation',change='unchanged')
        finding['before']['state']='observation'
        return src,ledger(src,[finding])

    def test_numbered_and_unmapped_observations_are_visible_without_deduction(self):
        for rule in ('R33',None):
            src,data=self.observation(rule)
            with self.subTest(rule=rule):
                _,result=g.validate(src,data);report=g.report(data,result)
                self.assertEqual(result['observations'],1)
                self.assertEqual(result['final_deductions'],0)
                self.assertEqual(result['final_score'],100)
                self.assertIn('observations: 1',report)
                self.assertIn('状态：observation',report)

    def test_unmapped_observation_cannot_be_critical(self):
        src,data=self.observation(None)
        data['issues'][0]['before']['critical']=True
        with self.assertRaises(ValueError):g.validate(src,data)

    def test_unmapped_confirmed_or_uncertain_is_rejected(self):
        for state in ('confirmed','uncertain'):
            src,data=self.observation(None)
            data['issues'][0]['before']['state']=state
            with self.subTest(state=state),self.assertRaises(ValueError):g.validate(src,data)

    def test_observation_cannot_authorize_edit(self):
        for rule in ('R33',None):
            src,data=self.observation(rule)
            data['issues'][0]['change']='edited'
            data['edits']=[patch(src,'A changed fixture.')]
            with self.subTest(rule=rule),self.assertRaisesRegex(ValueError,'Cannot edit unconfirmed issue'):
                g.apply_edits(src,data)


if __name__=='__main__':
    unittest.main()
