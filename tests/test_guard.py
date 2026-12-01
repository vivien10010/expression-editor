# coding: utf-8
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('guard',ROOT/'expression-editor/scripts/editor_guard.py')
g=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(g)

SYNTHETIC='Synthetic structural test; not a language-quality or human review result.'

def assessment(text,rule=None,state='clear',critical=False,start=0):
    return dict(state=state,rule=rule,start=start if text else None,quote=text,evidence=SYNTHETIC+' Fixture judgment supplied by test.',exception_check=SYNTHETIC+' Fixture exception recorded.',critical=critical)

def issue(text,rule='R12',after='',state='clear',ident='I001',change='edited'):
    item=dict(id=ident,group=ident,before=assessment(text,rule,'confirmed'),after=assessment(after,rule if state!='clear' else None,state),change=change,explanation=SYNTHETIC+' Fixture outcome.')
    if state in ('confirmed','uncertain'):item['unresolved_reason']='meaning_unclear' if state=='uncertain' else 'optional_effort'
    return item

def fixture_final(src,edits):
    """Compute fixture text only; intentionally does not validate proposed edits."""
    out=src
    for edit in sorted(edits,key=lambda e:e['start'],reverse=True):
        out=out[:edit['start']]+edit['after']+out[edit['end']:]
    return out

def attach_fixture_reviews(src,l):
    """Only for synthetic unit fixtures, never real customer ledgers."""
    final=fixture_final(src,l['edits'])
    l['reviews']={}
    for name,text in [('source_local',src),('source_document',src),('final_omission',final)]:
        l['reviews'][name]=dict(text_sha256=g.sha(text),covered_blocks=[b['id'] for b in g.blocks(text)],reviewer='synthetic structural test',note=SYNTHETIC)
    l['reviews']['final_omission']['method']='same_context'
    for item in l['issues']:
        if item['change']=='edited':
            item['post_review']=dict(final_sha256=g.sha(final),original_obstacle=SYNTHETIC+' Original fixture obstacle.',result_reason=SYNTHETIC+' Result fixture judgment.',preservation_check=SYNTHETIC+' Preservation fixture assertion.',context=dict(start=0,quote=final) if final.strip() else None)
    return l

def ledger(src,issues=None,edits=None):
    l=dict(version=g.REGISTRY['version'],source_sha256=g.sha(src),**g.bundle_hashes(),scenario='article',language='en',source_complete=True,final_complete=True,scope_note=SYNTHETIC,semantic_review_complete=True,protected_terms=[],locked_terms=[],issues=issues or [],edits=edits or [])
    return attach_fixture_reviews(src,l)

def patch(old,new):
    return dict(start=0,end=len(old),before=old,after=new,issue_ids=['I001'],reason=SYNTHETIC+' Proposed fixture patch.',fidelity={key:SYNTHETIC+' Fixture '+key for key in ('actor_action_object','conditions_negation','modality_scope_degree','attribution_unique_information','local_cohesion')})

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.src='The generation of the report should be performed before review.'
        self.new='The report should be generated before review.'
        self.l=ledger(self.src,[issue(self.src,after=self.new)],[patch(self.src,self.new)])
    def test_safe_repair(self):
        out,r=g.validate(self.src,self.l);self.assertEqual(out,self.new);self.assertEqual((r['original_score'],r['final_score']),(99,100));self.assertEqual(r['processing'],'本轮已确认问题全部解决')
    def test_unchanged_clean(self):
        out,r=g.validate(self.src,ledger(self.src));self.assertEqual(out,self.src);self.assertEqual(r['processing'],'无需修改')
    def test_stale_source(self):
        with self.assertRaisesRegex(ValueError,'hash'):g.validate(self.src+' ',self.l)
    def test_wrong_version(self):
        self.l['version']='1.1';self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_offset_mismatch(self):
        self.l['edits'][0]['start']=1;self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_final_quote_mismatch(self):
        self.l['issues'][0]['after']['quote']='Not actually the final text';self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_overlapping_patches(self):
        self.l['edits'].append(copy.deepcopy(self.l['edits'][0]));self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_duplicate_group(self):
        x=copy.deepcopy(self.l['issues'][0]);x['id']='I002';self.l['issues'].append(x);self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_tag_cannot_score(self):
        self.l['issues'][0]['before']['rule']='R27';self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_observation_cannot_block(self):
        x=issue(self.src,'R33',self.src,'observation',change='unchanged');x['before']['state']='observation';x['before']['critical']=True
        self.assertRaises(ValueError,g.validate,self.src,ledger(self.src,[x]))
    def test_observation_no_deduction(self):
        x=issue(self.src,'R33',self.src,'observation',change='unchanged');x['before']['state']='observation'
        _,r=g.validate(self.src,ledger(self.src,[x]));self.assertEqual(r['final_score'],100);self.assertEqual(r['observations'],1)
    def test_unknown_rule(self):
        self.l['issues'][0]['before']['rule']='R99';self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_numeric_change(self):
        src='The report is stored for 30 days.';new='The report is stored for 3 days.'
        self.assertRaises(ValueError,g.validate,src,ledger(src,[issue(src,after=new)],[patch(src,new)]))
    def test_protected_terms(self):
        self.l['protected_terms']=['generation'];self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_markup_protection(self):
        for src in ['# A heading','| A | B |','> A quotation','- Step one','`a_code_symbol`','[link](https://example.com)','---\nkey: value\n---','~~~py\nx=1\n~~~','    code line','Title\n=====']:
            with self.subTest(src=src):
                new=src.replace(src[-1],'X',1)
                self.assertRaises(ValueError,g.validate,src,ledger(src,[issue(src,after=new)],[patch(src,new)]))
    def test_new_markup_rejected(self):
        self.l['edits'][0]['after']='# A new heading'
        self.l['issues'][0]['after']['quote']='# A new heading'
        self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_one_side_incomplete_comparison(self):
        self.l['source_complete']=False
        _,r=g.validate(self.src,self.l)
        self.assertIsNone(r['original_score']);self.assertEqual(r['final_score'],100)
        self.assertFalse(r['comparison_complete'])
    def test_missing_fidelity(self):
        del self.l['edits'][0]['fidelity']['modality_scope_degree'];self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_no_semantic_review(self):
        self.l['semantic_review_complete']=False;self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_edit_requires_confirmed_issue(self):
        self.l['issues'][0]['before']['state']='uncertain';self.assertRaises(ValueError,g.validate,self.src,self.l)
    def test_incomplete_no_score(self):
        self.l['source_complete']=False;self.l['final_complete']=False
        _,r=g.validate(self.src,self.l);self.assertIsNone(r['original_score']);self.assertIsNone(r['final_score']);self.assertEqual(r['assessment'],'未完成评估')
    def test_critical_uncertain_blocks(self):
        x=issue(self.src,'R01',self.src,'uncertain',change='unchanged');x['before']['state']='uncertain';x['before']['critical']=x['after']['critical']=True
        _,r=g.validate(self.src,ledger(self.src,[x]));self.assertIsNone(r['final_score'])
    def test_minor_uncertain_does_not_block(self):
        x=issue(self.src,'R10',self.src,'uncertain',change='unchanged');x['before']['state']='uncertain'
        _,r=g.validate(self.src,ledger(self.src,[x]));self.assertEqual(r['final_score'],100);self.assertEqual(r['processing'],'仍有残留');self.assertEqual(r['assessment'],'达标')
    def make_unedited(self,rules):
        src='\n'.join('Passage '+chr(65+i) for i in range(len(rules)))
        issues=[];pos=0
        for i,rule in enumerate(rules):
            txt=src.splitlines()[i];x=issue(txt,rule,txt,'confirmed',f'I{i:03}',change='unchanged');x['before']['start']=x['after']['start']=pos;pos+=len(txt)+1;issues.append(x)
        return src,ledger(src,issues)
    def test_thresholds_and_residual(self):
        for rules,score,status in [(['R12','R12'],98,'达标'),(['R12']*5,95,'达标'),(['R12']*6,94,'未达标'),(['R01'],95,'未达标')]:
            src,l=self.make_unedited(rules);_,r=g.validate(src,l);self.assertEqual(r['final_score'],score);self.assertEqual(r['assessment'],status);self.assertEqual(r['processing'],'仍有残留')
    def test_critical_other_rule(self):
        src,l=self.make_unedited(['R42']);l['issues'][0]['before']['critical']=l['issues'][0]['after']['critical']=True
        _,r=g.validate(src,l);self.assertEqual(r['final_score'],97);self.assertEqual(r['assessment'],'未达标')
    def test_floor_keeps_total(self):
        src,l=self.make_unedited(['R06']*21);_,r=g.validate(src,l);self.assertEqual(r['final_deductions'],105);self.assertEqual(r['final_score'],0)
    def test_reassessment_not_repair(self):
        x=issue(self.src,after=self.src,change='reassessment');_,r=g.validate(self.src,ledger(self.src,[x]));self.assertEqual(r['reassessments'],1);self.assertEqual(r['edited_issues_resolved'],0)
    def test_unchanged_cannot_refund(self):
        x=issue(self.src,after=self.src,change='unchanged');self.assertRaises(ValueError,g.validate,self.src,ledger(self.src,[x]))
    def test_multibyte_crlf_offsets(self):
        src='前言\r\n'+self.src;new='前言\r\n'+self.new
        item=issue(self.src,after=self.new);edit=patch(self.src,self.new)
        for st in ('before','after'):item[st]['start']=4
        edit['start']=4;edit['end']=len(src);l=ledger(src,[item],[edit])
        out,_=g.validate(src,l);self.assertEqual(out,new)
    def test_cli_files_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);(base/'input.md').write_bytes(self.src.encode());(base/'ledger.json').write_text(json.dumps(self.l))
            cmd=[sys.executable,str(ROOT/'expression-editor/scripts/editor_guard.py'),str(base/'input.md'),'--ledger',str(base/'ledger.json'),'--out',str(base/'run')]
            first=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(first.returncode,0,first.stderr)
            self.assertEqual((base/'run/input_revised.md').read_text(),self.new);self.assertEqual((base/'input.md').read_text(),self.src)
            self.assertTrue((base/'run/input_edit_report.md').exists());self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)

if __name__=='__main__':unittest.main()
