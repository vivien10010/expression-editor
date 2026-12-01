"""Synthetic protocol tests; not human acceptance or language-quality proof."""
import copy
import unittest
from test_guard import g, assessment, issue, ledger, patch

def decision(action='revise'):
    return dict(source='Synthetic editor decision supplied by test; not a real review',
                decision=action,scope='This fixture passage only',reason='Use direct viewing language in this passage.')

class HumanAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.src='For evenings when you would rather not be asked anything.'
        self.new='For evenings when you would rather watch without making choices.'
        self.i=issue(self.src,after=self.new)
        self.i['before'].update(state='human_required',rule=None,critical=False)
        self.i['human_decision']=decision()
        self.l=ledger(self.src,[self.i],[patch(self.src,self.new)])

    def pending(self):
        i=copy.deepcopy(self.i)
        i.update(after=copy.deepcopy(i['before']),change='unchanged',unresolved_reason='meaning_unclear')
        return ledger(self.src,[i])

    def test_unmapped_human_requirement_can_be_repaired_without_fake_deduction(self):
        out,r=g.validate(self.src,self.l)
        self.assertEqual(out,self.new)
        self.assertEqual((r['original_score'],r['final_score']),(100,100))
        self.assertEqual((r['human_required_count'],r['human_resolved_count'],r['human_pending_count']),(1,1,0))
        self.assertEqual(r['edited_issues_resolved'],0)
        self.assertEqual(r['assessment'],'达标')

    def test_pending_requirement_blocks_acceptance_at_100(self):
        _,r=g.validate(self.src,self.pending())
        self.assertEqual(r['final_score'],100)
        self.assertEqual(r['human_pending_count'],1)
        self.assertEqual(r['assessment'],'未达标')
        self.assertEqual(r['processing'],'仍有残留')
        self.assertFalse(r['preferred'])

    def test_missing_human_source_rejected(self):
        del self.l['issues'][0]['human_decision']
        with self.assertRaisesRegex(ValueError,'explicit human decision'):g.validate(self.src,self.l)

    def test_empty_source_rejected(self):
        self.l['issues'][0]['human_decision']['source']=''
        with self.assertRaisesRegex(ValueError,'Human decision source'):g.validate(self.src,self.l)

    def test_cannot_downgrade_human_requirement_to_observation(self):
        l=self.pending();l['issues'][0]['after']['state']='observation';l['issues'][0]['change']='reassessment'
        with self.assertRaisesRegex(ValueError,'mere observation'):g.validate(self.src,l)

    def test_cannot_erase_requirement_without_an_edit(self):
        l=self.pending();i=l['issues'][0]
        i['after']=assessment(self.src);i['change']='reassessment'
        with self.assertRaisesRegex(ValueError,'actual reviewed edit'):g.validate(self.src,l)

    def test_human_required_state_cannot_invent_a_rule(self):
        self.l['issues'][0]['before']['rule']='R15'
        with self.assertRaisesRegex(ValueError,'no invented rule'):g.validate(self.src,self.l)

    def test_human_retention_does_not_get_default_deduction(self):
        i=issue(self.src,after=self.src,change='unchanged')
        i['before']=assessment(self.src);i['human_decision']=decision('retain')
        _,r=g.validate(self.src,ledger(self.src,[i]))
        self.assertEqual(r['original_score'],100)
        self.assertEqual(r['human_required_count'],0)

    def test_cannot_penalize_human_retention(self):
        self.l['issues'][0]['human_decision']=decision('retain')
        with self.assertRaises(ValueError):g.validate(self.src,self.l)

    def test_human_request_does_not_bypass_locked_material(self):
        self.l['locked_terms']=['evenings']
        with self.assertRaisesRegex(ValueError,'protected markup/content'):g.validate(self.src,self.l)

    def test_human_request_does_not_bypass_numeric_guard(self):
        src='The plan lasts 30 days.';new='The plan lasts 3 days.'
        i=issue(src,after=new);i['before'].update(state='human_required',rule=None)
        i['human_decision']=decision()
        with self.assertRaisesRegex(ValueError,'numeric tokens'):g.validate(src,ledger(src,[i],[patch(src,new)]))

    def test_scored_human_issue_is_charged_once(self):
        self.l['issues'][0]['before'].update(state='confirmed',rule='R11')
        _,r=g.validate(self.src,self.l)
        self.assertEqual(r['original_deductions'],2)
        self.assertEqual(r['human_resolved_count'],1)
        self.assertEqual(r['edited_issues_resolved'],1)

    def test_readable_report_carries_human_requirement_and_source(self):
        l=self.pending();_,r=g.validate(self.src,l);out=g.report(l,r)
        self.assertIn('human_pending_count: 1',out)
        self.assertIn('Synthetic editor decision supplied by test',out)
        self.assertIn('状态：human_required',out)

    def test_another_issue_cannot_modify_human_retained_text(self):
        retained=issue(self.src,after=self.new,ident='I002',change='unchanged')
        retained['before']=assessment(self.src)
        retained['human_decision']=decision('retain')
        self.l['issues'].append(retained)
        with self.assertRaisesRegex(ValueError,'human-retained passage'):g.validate(self.src,self.l)

if __name__=='__main__':unittest.main()
