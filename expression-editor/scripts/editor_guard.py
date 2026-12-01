#!/usr/bin/env python3
"""Apply an Agent-reviewed ledger, validate locations/protected text, score, render.
Standard library only. This is NOT a semantic detector or proof of fidelity.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

REGISTRY = json.loads((Path(__file__).resolve().parents[1] / 'references/rules.json').read_text(encoding='utf-8'))
RULES = {r['id']: r for r in REGISTRY['rules']}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def number_tokens(text):
    return Counter(re.findall(r'(?<!\w)\d+(?:[.,]\d+)*(?:%|％)?', text))


def protected_ranges(text, extra):
    """Conservative source spans; semantic restrictions are checked by the Agent."""
    spans = []
    offset = 0
    fence = None
    frontmatter = text.startswith('---\n') or text.startswith('---\r\n')
    for i, line in enumerate(text.splitlines(keepends=True)):
        end = offset + len(line)
        if frontmatter:
            spans.append((offset, end))
            if i > 0 and line.strip() in ('---', '...'):
                frontmatter = False
        elif fence:
            spans.append((offset, end))
            if re.match(r'^\s{0,3}' + re.escape(fence[0]) + '{' + str(fence[1]) + r',}\s*$', line.rstrip()):
                fence = None
        elif re.match(r'^\s{0,3}(`{3,}|~{3,})', line):
            marker = re.match(r'^\s{0,3}(`{3,}|~{3,})', line).group(1)
            fence = (marker[0], len(marker))
            spans.append((offset, end))
        elif re.match(r'^\s*(?:#{1,6}\s|>|[-*+]\s|\d+[.)]\s|\[[^\]]+\]:)', line) or '|' in line or line.startswith(('    ', '\t')):
            spans.append((offset, end))
        elif re.match(r'^\s*(?:=+|-+)\s*$', line):
            spans.append((offset, end))
            if i > 0:
                prev = text[:offset].splitlines(keepends=True)[-1]
                spans.append((offset-len(prev), offset))
        offset = end
    for pattern in (r'(`+)[^\n]*?\1', r'https?://[^\s<>]+', r'!?\[[^\]\n]*\]\([^\n]*?\)', r'<[^>\n]+>'):
        spans.extend((m.start(), m.end()) for m in re.finditer(pattern, text))
    for term in extra:
        require(isinstance(term, str) and term, 'Protected terms must be nonempty strings')
        spans.extend((m.start(), m.end()) for m in re.finditer(re.escape(term), text))
    return spans


def stage_check(stage, text, label):
    require(isinstance(stage, dict), f'{label}: missing assessment')
    state = stage.get('state')
    require(state in ('confirmed', 'clear', 'uncertain', 'observation', 'human_required'), f'{label}: invalid state')
    require(isinstance(stage.get('evidence'), str) and stage['evidence'].strip(), f'{label}: evidence required')
    require(isinstance(stage.get('exception_check'), str) and stage['exception_check'].strip(), f'{label}: exception check required')
    require(type(stage.get('critical')) is bool, f'{label}: critical must be boolean')
    rule = stage.get('rule')
    require(rule is None or rule in RULES, f'{label}: unknown rule')
    if state == 'clear':
        require(rule is None and not stage['critical'], f'{label}: clear assessment cannot carry a rule or critical flag')
    elif state == 'human_required':
        require(rule is None and not stage['critical'], f'{label}: human requirement has no invented rule/penalty')
    elif state == 'observation' and rule is None:
        require(not stage['critical'], f'{label}: unmapped observation cannot be critical')
    else:
        require(rule in RULES, f'{label}: rule required')
    if state == 'confirmed':
        require(RULES[rule]['mode'] == 'score', f'{label}: non-scoring rule cannot be confirmed')
    if rule and RULES[rule]['mode'] != 'score':
        require(state == 'observation' and not stage['critical'], f'{label}: tags/observations cannot block or score')
    quote = stage.get('quote', '')
    require(isinstance(quote, str), f'{label}: quote must be text')
    if quote:
        start = stage.get('start')
        require(type(start) is int and start >= 0 and text[start:start+len(quote)] == quote, f'{label}: source location/quote mismatch')
    else:
        require(state == 'clear' and stage.get('start') is None, f'{label}: non-clear finding needs exact location')
    points = RULES[rule]['points'] if state == 'confirmed' else 0
    critical = state == 'confirmed' and (RULES[rule]['critical'] or stage['critical'])
    uncertain_critical = state == 'uncertain' and stage['critical']
    return points, critical, uncertain_critical


def bundle_hashes():
    base = Path(__file__).resolve().parents[1]
    names = ['SKILL.md', 'references/decision-policy.md', 'references/rule-cards.md',
             'references/decision-cases.md', 'references/execution.md', 'references/human-authority.md']
    h = hashlib.sha256()
    for name in names:
        h.update(name.encode('utf-8') + b'\0' + (base/name).read_bytes() + b'\0')
    return dict(rules_sha256=hashlib.sha256((base/'references/rules.json').read_bytes()).hexdigest(),
                policy_sha256=h.hexdigest())


def blocks(text):
    """Nonblank line runs for coverage bookkeeping, not semantic block labels."""
    result, start, offset = [], None, 0
    for line in text.splitlines(keepends=True):
        if line.strip() and start is None:
            start = offset
        if not line.strip() and start is not None:
            result.append(dict(id=f'B{len(result)+1:04}', start=start, end=offset,
                               sha256=sha(text[start:offset])))
            start = None
        offset += len(line)
    if start is not None:
        result.append(dict(id=f'B{len(result)+1:04}', start=start, end=offset,
                           sha256=sha(text[start:offset])))
    return result


def manifest(text):
    return dict(version=REGISTRY['version'], text_sha256=sha(text), characters=len(text),
                blocks=blocks(text), **bundle_hashes())


def nonempty(value, label):
    require(isinstance(value, str) and bool(value.strip()), label + ' required')


def reference(ref, text, label):
    require(isinstance(ref, dict), label + ' must be an exact text reference')
    start, quote = ref.get('start'), ref.get('quote')
    require(type(start) is int and start >= 0 and isinstance(quote, str) and quote and
            text[start:start+len(quote)] == quote, label + ' location/quote mismatch')
    return start, start+len(quote)


def check_base(source, ledger):
    require(isinstance(ledger,dict), 'Ledger must be an object')
    require(ledger.get('version') == REGISTRY['version'], 'Rule version mismatch')
    require(ledger.get('source_sha256') == sha(source), 'Input changed or wrong source hash')
    for key, value in bundle_hashes().items():
        require(ledger.get(key) == value, key + ' mismatch: reload the current rule package')
    require(ledger.get('scenario') in ('diagnosis', 'article', 'planning', 'unknown'), 'Invalid scenario')
    nonempty(ledger.get('language'), 'Language')
    for key in ('source_complete', 'final_complete', 'semantic_review_complete'):
        require(type(ledger.get(key)) is bool, key + ' must be boolean')
    nonempty(ledger.get('scope_note'), 'Scope note')
    issues, edits = ledger.get('issues'), ledger.get('edits')
    require(isinstance(issues, list) and isinstance(edits, list), 'issues and edits must be lists')
    require(all(isinstance(x, dict) for x in issues+edits), 'Issue/patch must be an object')
    ids = [x.get('id') for x in issues]
    groups = [x.get('group') for x in issues]
    require(all(isinstance(i, str) and i for i in ids+groups), 'Issue/group IDs required')
    require(len(set(ids)) == len(ids) and len(set(groups)) == len(groups), 'Duplicate issue or semantic group: merge before scoring')
    for key in ('protected_terms', 'locked_terms'):
        require(isinstance(ledger.get(key), list), key + ' must be a list')
        require(all(isinstance(x, str) and x for x in ledger[key]), key + ' requires nonempty strings')
    for issue in issues:
        stage_check(issue.get('before'), source, issue['id']+'/before')
        human = issue.get('human_decision')
        if any(issue.get(side, {}).get('state') == 'human_required' for side in ('before','after')):
            require(isinstance(human,dict) and human.get('decision') == 'revise', 'Human requirement needs explicit human decision')
        if human is not None:
            require(isinstance(human,dict) and human.get('decision') in ('revise','retain'), 'Invalid human decision')
            for key in ('source','scope','reason'):
                nonempty(human.get(key), 'Human decision '+key)
            require(bool(issue['before'].get('quote')), 'Human decision needs an original passage')
            if human['decision'] == 'retain':
                require(issue['before']['state'] == 'clear', 'Human retention overrides the default deduction')
            else:
                require(issue['before']['state'] in ('confirmed','human_required'), 'Human-required revision cannot be downgraded to observation/retention')


def apply_edits(source, ledger):
    """Check proposed patches; this preview never creates post-review results."""
    check_base(source, ledger)
    issues, edits = ledger['issues'], ledger['edits']
    ids = [x['id'] for x in issues]
    human_locks = [(i['before']['start'], i['before']['start']+len(i['before']['quote']))
                   for i in issues if i.get('human_decision',{}).get('decision')=='retain']
    hard = protected_ranges(source, ledger['locked_terms'])
    spans = protected_ranges(source, ledger['protected_terms'] + ledger['locked_terms'])
    require(all(type(e.get('start')) is int and type(e.get('end')) is int for e in edits), 'Invalid edit offsets')
    ordered = sorted(edits, key=lambda e:e['start'])
    last, linked, allowed_deletions = -1, set(), []
    for e in ordered:
        a,b = e['start'],e['end']
        require(0 <= a < b <= len(source), 'Invalid edit offsets')
        require(a >= last, 'Overlapping edits; combine/reassess')
        last = b
        require(source[a:b] == e.get('before'), 'Edit text differs from original snapshot')
        require(not any(a < y and b > x for x,y in human_locks), 'Edit overlaps a human-retained passage')
        require(isinstance(e.get('after'), str) and e['after'] != e['before'], 'Edit must contain changed text')
        require(isinstance(e.get('issue_ids'), list) and e['issue_ids'] and set(e['issue_ids']) <= set(ids), 'Edit must link to existing issues')
        linked.update(e['issue_ids'])
        for ident in e['issue_ids']:
            issue = next(x for x in issues if x['id'] == ident)
            require(issue['before']['state'] in ('confirmed','human_required'), 'Cannot edit unconfirmed issue')
            q, start = issue['before'].get('quote',''), issue['before'].get('start',-1)
            require(q and a < start+len(q) and b > start, 'Edit is unrelated to linked issue location')
        require(number_tokens(e['before']) == number_tokens(e['after']), 'Edit changes numeric tokens; suggest instead')
        if 'retained_evidence' in e:
            require(isinstance(e['retained_evidence'],list) and e['retained_evidence'], 'Retained proposition evidence required')
            for ref in e['retained_evidence']:
                x,y = reference(ref,source,'Retained evidence')
                require(not any(x < z['end'] and y > z['start'] for z in ordered), 'Retained evidence is edited')
        mode = e.get('edit_mode', 'standard')
        require(mode in ('standard','redundant_term_deletion'), 'Invalid edit_mode')
        if mode == 'redundant_term_deletion':
            require(e['after'] == '', 'Term deletion mode only supports exact deletion')
            require(all(next(x for x in issues if x['id']==i)['before']['rule'] in ('R21','R22','R23','R26') for i in e['issue_ids']), 'Term deletion requires a confirmed repetition rule')
            require(not any(a < y and b > x for x,y in hard), 'Edit touches locked content or protected markup')
            touched = [(x,y) for x,y in spans if a < y and b > x]
            require(touched and all(a <= x and y <= b for x,y in touched), 'Term deletion must remove whole occurrences')
            refs = e.get('retained_evidence')
            require(isinstance(refs,list) and refs, 'Retained proposition evidence required')
            for ref in refs:
                x,y = reference(ref, source, 'Retained evidence')
                require(not any(x < z['end'] and y > z['start'] for z in ordered), 'Retained evidence is edited')
            for x,y in touched:
                require(any(source[x:y] in ref['quote'] for ref in refs), 'Deleted term is missing from retained evidence')
            allowed_deletions.append((a,b))
        else:
            require(not any(a < y and b > x for x,y in spans), 'Edit touches protected markup/content; suggest instead')
        if not e['after'].strip():
            require(e['after'] == '', 'Deletion must use an empty string, not whitespace')
            dr = e.get('deletion_review')
            require(isinstance(dr,dict) and dr.get('kind') in ('wrapper','restatement','paragraph'), 'Deletion review required')
            for k in ('unique_information','function','cohesion'):
                nonempty(dr.get(k), 'Deletion '+k)
            if mode == 'redundant_term_deletion':
                require(dr['kind'] in ('restatement','paragraph'), 'Term deletion must be a restatement/paragraph')
            if dr['kind'] == 'paragraph':
                # Blank-line boundaries, not merely line boundaries.
                left = a == 0 or re.search(r'(?:\r?\n)[ \t]*(?:\r?\n)$',source[:a])
                right = b == len(source) or re.match(r'^(?:\r?\n)[ \t]*(?:\r?\n)',source[b:])
                require(left and right, 'Whole paragraph bounds required')
            else:
                require('\n' not in e['before'] and '\r' not in e['before'], 'Inline deletion cannot cross lines')
            # Prevent a deletion from silently fusing words across its edges.
            if a and b < len(source):
                require(not (source[a-1].isalnum() and source[b].isalnum()), 'Deletion joins word tokens')
        else:
            require(e['before'].count('\n') == e['after'].count('\n'), 'Edit changes structure; suggest instead')
        nonempty(e.get('reason'), 'Edit reason')
        checks = e.get('fidelity', {})
        require(isinstance(checks,dict), 'Fidelity must be an object')
        fields = ('actor_action_object','conditions_negation','modality_scope_degree','attribution_unique_information','local_cohesion')
        for key in fields:nonempty(checks.get(key), 'Specific fidelity evidence: '+key)
        require(len(set(checks[k].strip() for k in fields)) > 1, 'Repeated boilerplate fidelity evidence')
    deletion_runs = []
    for e in ordered:
        if e['after'] == '':
            if deletion_runs and deletion_runs[-1][1] == e['start']:
                deletion_runs[-1][1] = e['end']
            else:
                deletion_runs.append([e['start'],e['end']])
    for a,b in deletion_runs:
        if a and b < len(source):
            require(not (source[a-1].isalnum() and source[b].isalnum()), 'Adjacent deletions join word tokens')
    revised = source
    for e in reversed(ordered):revised = revised[:e['start']] + e['after'] + revised[e['end']:]

    expected = [source[a:b] for a,b in sorted(set(spans)) if not any(x <= a and b <= y for x,y in allowed_deletions)]
    actual = [revised[a:b] for a,b in sorted(set(protected_ranges(revised,ledger['protected_terms']+ledger['locked_terms'])))]
    require(expected == actual, 'Revision introduces or changes protected structure/terms')
    return revised, linked


def check_reviews(source, revised, ledger):
    reviews = ledger.get('reviews')
    require(isinstance(reviews,dict), 'Review records required; completion flags alone are insufficient')
    for name,text,complete in [('source_local',source,ledger['source_complete']),
                               ('source_document',source,ledger['source_complete']),
                               ('final_omission',revised,ledger['final_complete'])]:
        rec = reviews.get(name)
        require(isinstance(rec,dict), name+' review required')
        require(rec.get('text_sha256') == sha(text), name+' review hash mismatch')
        covered = rec.get('covered_blocks')
        valid = {b['id'] for b in blocks(text)}
        require(isinstance(covered,list) and all(isinstance(x,str) for x in covered), name+' covered_blocks required')
        require(len(covered)==len(set(covered)) and set(covered)<=valid, name+' invalid/duplicate coverage')
        if complete:
            require(set(covered)==valid, name+' incomplete coverage')
            nonempty(rec.get('reviewer'), name+' reviewer')
            nonempty(rec.get('note'), name+' review note')
        if name == 'final_omission':
            require(rec.get('method') in ('fresh_context','same_context','not_run'), 'Final review method required')
            if complete:require(rec['method']!='not_run', 'Final omission review not run')
    for issue in ledger['issues']:
        if issue['change'] == 'edited' and ledger['final_complete']:
            rec = issue.get('post_review')
            require(isinstance(rec,dict), 'Edited issue needs explicit post_review')
            require(rec.get('final_sha256') == sha(revised), 'Post-review hash mismatch')
            for key in ('original_obstacle','result_reason','preservation_check'):
                nonempty(rec.get(key), 'Post-review '+key)
            require(len(set(rec[k].strip() for k in ('original_obstacle','result_reason','preservation_check'))) > 1, 'Repeated boilerplate post-review')
            if revised.strip():reference(rec.get('context'), revised, 'Post-review context')
            else:require(rec.get('context') is None, 'Empty final draft requires null context')
        if issue['after']['state'] in ('confirmed','uncertain','human_required'):
            require(issue.get('unresolved_reason') in ('protected','meaning_unclear','permission','failed_review','optional_effort'), 'Residual issue needs unresolved_reason')
        human=issue.get('human_decision')
        if human:
            if human['decision']=='retain':
                require(issue['after']['state']=='clear' and issue['change']=='unchanged', 'Do not edit or penalize human-retained passage')
                require(issue['after']['quote']==issue['before']['quote'], 'Human-retained passage must remain unchanged')
            else:
                require(issue['after']['state'] in ('clear','confirmed','human_required'), 'Human-required revision cannot become a mere observation')
                if issue['after']['state']=='clear':
                    require(issue['change']=='edited', 'Human-required revision needs an actual reviewed edit')


def validate(source, ledger):
    revised, linked = apply_edits(source, ledger)
    issues, edits = ledger['issues'], ledger['edits']
    require(not edits or ledger['semantic_review_complete'] or not ledger['final_complete'], 'Final edits need completed semantic review')
    before_total = after_total = critical_before = critical_after = 0
    u_before = u_after = False
    new_count = resolved = residual = uncertain = observations = reassessments = 0
    human_required = human_resolved = human_pending = 0
    for issue in issues:
        bp,bc,bu = stage_check(issue['before'],source,issue['id']+'/before')
        ap,ac,au = stage_check(issue['after'],revised,issue['id']+'/after')
        before_total += bp; after_total += ap;critical_before += int(bc);critical_after += int(ac)
        u_before |= bu;u_after |= au
        change=issue.get('change')
        require(change in ('edited','unchanged','reassessment','new'), 'Invalid change classification')
        require(isinstance(issue.get('explanation'), str) and issue['explanation'].strip(), 'Outcome explanation required')
        if change == 'edited':
            require(issue['id'] in linked, 'Edited finding has no patch')
        if change == 'unchanged':
            require(issue['id'] not in linked and bp == ap and issue['before']['state'] == issue['after']['state'] and issue['before']['rule'] == issue['after']['rule'] and issue['before']['critical'] == issue['after']['critical'], 'Unchanged finding changed assessment')
        if change in ('reassessment','new'):
            require(issue['id'] not in linked, 'Classify patched finding as edited')
        if change == 'new':
            require(issue['before']['state'] == 'clear', 'New issue must have clear/absent before stage')
            new_count += int(ap > 0)
        if change == 'reassessment':reassessments += 1
        if bp and not ap and issue['after']['state']=='clear' and change=='edited':resolved += 1
        residual += int(ap > 0)
        uncertain += int(issue['after']['state']=='uncertain')
        observations += int(issue['after']['state']=='observation')
        if issue.get('human_decision',{}).get('decision')=='revise':
            human_required += 1
            human_resolved += int(issue['after']['state']=='clear' and change=='edited')
            human_pending += int(issue['after']['state']!='clear')
    check_reviews(source, revised, ledger)
    original_complete=ledger['source_complete'] and not u_before
    final_complete=ledger['final_complete'] and not u_after and (not edits or ledger['semantic_review_complete'])
    original_score=max(0,100-before_total) if original_complete else None
    final_score=max(0,100-after_total) if final_complete else None
    assessment='未完成评估' if not final_complete else ('达标' if final_score >= REGISTRY['threshold'] and not critical_after and not human_pending else '未达标')
    processing=('未完成处理' if not final_complete else '仍有残留' if residual or uncertain or human_pending else '本轮已确认问题全部解决' if edits else '无需修改')
    summary=dict(comparison_complete=bool(original_complete and final_complete),version=REGISTRY['version'],source_sha256=sha(source),revised_sha256=sha(revised),original_score=original_score,final_score=final_score,
                 original_deductions=before_total,final_deductions=after_total,assessment=assessment,processing=processing,
                 preferred=bool(final_complete and final_score >= REGISTRY['preferred'] and not critical_after and not human_pending),
                 critical_before=critical_before,critical_after=critical_after,residual_count=residual,uncertain_count=uncertain,
                 observations=observations,edited_issues_resolved=resolved,reassessments=reassessments,new_issues=new_count,patch_count=len(edits),
                 human_required_count=human_required,human_resolved_count=human_resolved,human_pending_count=human_pending,
                 final_review_method=ledger['reviews']['final_omission']['method'],
                 residual_reasons=dict(Counter(i['unresolved_reason'] for i in issues if i['after']['state'] in ('confirmed','uncertain','human_required'))),
                 **bundle_hashes())
    return revised, summary


def report(ledger, result):
    lines=['# 表达编辑报告','',f"规则版本：{result['version']}",f"场景：{ledger['scenario']}；语言：{ledger['language']}",f"评估范围：{ledger['scope_note']}",'']
    for k in ('original_score','final_score','original_deductions','final_deductions','assessment','processing','preferred','critical_after','residual_count','uncertain_count','observations','human_required_count','human_resolved_count','human_pending_count','reassessments','comparison_complete','final_review_method','residual_reasons'):
        lines.append(f"- {k}: {'未完成' if result[k] is None else result[k]}")
    lines += ['','分数仅用于本文件同版本对照；表达达标不代表事实或完整QC通过。','']
    lines += ['## 检查范围与复检方式','']
    for name, rec in ledger['reviews'].items():
        lines += [f"- {name}：已记录 {len(rec['covered_blocks'])} 个范围；复核者：{rec.get('reviewer','未完成')}；{rec.get('note','')}"]
    lines += ['','完整范围、哈希和记录见 review_ledger.json；覆盖记录不等于语言判断已经独立验证。','']
    for issue in ledger['issues']:
        lines += [f"## {issue['id']} / {issue['group']}",'',f"处理类型：{issue['change']}",f"结果依据：{issue['explanation']}",'']
        if issue.get('human_decision'):
            hd=issue['human_decision']
            lines += [f"人工结论：{hd['decision']}；来源：{hd['source']}；适用范围：{hd['scope']}",f"人工依据：{hd['reason']}",'']
        if issue.get('unresolved_reason'):lines += [f"未解决原因：{issue['unresolved_reason']}",'']
        if issue.get('post_review'):
            pr=issue['post_review']
            lines += [f"原问题：{pr['original_obstacle']}", f"复评理由：{pr['result_reason']}", f"保真复核：{pr['preservation_check']}",'']
        for side in ('before','after'):
            st=issue[side];r=st['rule'];pts=RULES[r]['points'] if st['state']=='confirmed' else 0
            lines += [f"### {side}",f"位置：字符偏移{st.get('start')}；规则：{r or '无'}；状态：{st['state']}；扣分：{pts}",'']
            lines += ['> '+line for line in st.get('quote','').splitlines()]
            lines += ['',f"判断依据：{st['evidence']}",f"例外核对：{st['exception_check']}",'']
    lines += ['## 修改与保真记录','']
    for e in ledger['edits']:
        lines += [f"### {', '.join(e['issue_ids'])}，原稿字符范围 [{e['start']}, {e['end']})",f"修改理由：{e['reason']}",'改后：']
        lines += ['> '+line for line in e['after'].splitlines()]
        lines += [f'- {k}: {v}' for k,v in e['fidelity'].items()]
        lines += ['']
    lines += ['## 回退与未决补充','',ledger.get('rollback_note','无回退记录。'),'','语义保真由执行Agent逐项复核；脚本仅验证记录、位置、受保护文本及计分，不能证明事实正确。']
    return '\n'.join(lines)+'\n'


def skeleton(source):
    reviews = {name:dict(text_sha256=sha(source),covered_blocks=[],reviewer='',note='')
               for name in ('source_local','source_document','final_omission')}
    reviews['final_omission']['method']='not_run'
    return dict(version=REGISTRY['version'],source_sha256=sha(source),**bundle_hashes(),
                scenario='unknown',language='unknown',source_complete=False,final_complete=False,
                scope_note='Evaluation not started.',semantic_review_complete=False,
                protected_terms=[],locked_terms=[],issues=[],edits=[],reviews=reviews,rollback_note='')


def write_outputs(out, source_path, outputs):
    require(out.resolve() != source_path.parent.resolve(), 'Use a separate run output directory')
    require(not out.exists(), 'Output directory already exists; use a new run directory')
    out.mkdir(parents=True,exist_ok=False)
    for name,content in outputs.items():
        with (out/name).open('xb') as f:f.write(content.encode('utf-8'))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('--ledger',type=Path)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--prepare',type=Path,help='Create an incomplete ledger skeleton; never assign findings or completion')
    ap.add_argument('--preview',action='store_true',help='Apply checked patches into a draft for review; no final score')
    args=ap.parse_args()
    source=args.source.read_bytes().decode('utf-8')
    if args.prepare:
        require(not args.ledger and not args.preview and not args.out,'--prepare cannot be combined with --ledger/--preview/--out')
        with args.prepare.open('x',encoding='utf-8') as f:json.dump(skeleton(source),f,ensure_ascii=False,indent=2)
        print(json.dumps({'status':'NOT_REVIEWED','ledger':str(args.prepare),'manifest':manifest(source)},ensure_ascii=False));return
    if not args.ledger:
        require(not args.preview and not args.out, '--ledger required')
        print(json.dumps(manifest(source),ensure_ascii=False,indent=2));return
    require(args.out is not None,'--out is required with --ledger')
    ledger=json.loads(args.ledger.read_text(encoding='utf-8'))
    if args.preview:
        revised,_=apply_edits(source,ledger)
        write_outputs(args.out,args.source,{args.source.stem+'_DRAFT.md':revised,
            'draft_manifest.json':json.dumps(manifest(revised),ensure_ascii=False,indent=2)+'\n'})
        print(json.dumps(dict(status='DRAFT_ONLY',final_score=None,manifest=manifest(revised)),ensure_ascii=False));return
    revised,result=validate(source,ledger)
    outputs={args.source.stem+'_revised.md':revised,args.source.stem+'_edit_report.md':report(ledger,result),
             'run_result.json':json.dumps(result,ensure_ascii=False,indent=2)+'\n',
             'review_ledger.json':json.dumps(ledger,ensure_ascii=False,indent=2)+'\n'}
    write_outputs(args.out,args.source,outputs)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,UnicodeError,OSError,json.JSONDecodeError) as exc:
        print('Validation failed: '+str(exc),file=sys.stderr);sys.exit(2)
