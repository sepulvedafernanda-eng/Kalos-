"""Summarize real Lighthouse output; fail the CI audit if any category is below 90."""
import json,sys
from pathlib import Path
report=json.loads(Path(sys.argv[1]).read_text())
scores={k:round(v['score']*100) for k,v in report['categories'].items()}
print('Lighthouse scores:',json.dumps(scores), 'URL:',report.get('finalDisplayedUrl',report.get('finalUrl','')))
for key,audit in report['audits'].items():
 if audit.get('score')==0:print('Finding:',key,audit['title'],audit.get('displayValue',''))
summary=Path(__import__('os').environ.get('GITHUB_STEP_SUMMARY','audit/summary.md'))
summary.parent.mkdir(parents=True,exist_ok=True)
summary.write_text('# KALOS Lighthouse\n\n'+'\n'.join(f'- {k}: {v}' for k,v in scores.items())+'\n')
raise SystemExit(any(score<90 for score in scores.values()) or report['audits'].get('label-content-name-mismatch',{}).get('score')==0)
