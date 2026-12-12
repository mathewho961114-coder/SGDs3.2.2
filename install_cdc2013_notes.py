import hashlib,json,os,shutil,sys
from pathlib import Path
stage=Path(sys.argv[1]).resolve(strict=True);root=Path(sys.argv[2]).resolve(strict=True)
old=json.loads((root/'死亡原因資料.json').read_text(encoding='utf8'));new=json.loads((stage/'死亡原因資料.json').read_text(encoding='utf8'))
assert old.keys()==new.keys()
for section,value in old.items():
 if section=='usa':
  assert set(new[section])-set(value)=={'2013'}
  for year,row in value.items():
   before={k:v for k,v in row.items() if k!='age_note'};after={k:v for k,v in new[section][year].items() if k!='age_note'}
   assert before==after,year
   assert '日數未明' in new[section][year]['age_note'] and '週數未明' in new[section][year]['age_note']
 else:assert new[section]==value,section
row=new['usa']['2013'];assert row['weekly_totals']==[12875,1389,905,698]
assert [sum(r['weekly_values'][i] for r in row['rows']) for i in range(4)]==row['weekly_totals']
for name in ['死亡原因資料.json','docs/補充歷年死因資料.md','tests/test_us_mortality_weekly.py']:
 src=stage/name;dst=root/name;assert src.is_file() and dst.parent.resolve().is_relative_to(root) and not dst.is_symlink()
 tmp=dst.with_name(dst.name+'.tmp');assert not tmp.exists();shutil.copyfile(src,tmp)
 assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(tmp.read_bytes()).digest();os.replace(tmp,dst)
print('Installed validated 2013 data and age notes; no backups created')
