import hashlib,os,shutil,sys
from pathlib import Path
source=Path(sys.argv[1]).resolve(strict=True);target=Path(sys.argv[2]).resolve(strict=True)
files=['static/index.html','static/app.js','static/style.css','static/causes-filters.js',
       'tests/weekly_all_causes.test.js','tests/us_mortality_weekly.test.js','tests/test_pie.js']
def digest(p):return hashlib.sha256(p.read_bytes()).digest()
for name in files:
    src=source/name;dst=target/name
    assert src.is_file() and dst.is_file() and not dst.is_symlink() and dst.resolve().is_relative_to(target)
    tmp=dst.with_name(dst.name+'.tmp');assert not tmp.exists()
    shutil.copyfile(src,tmp)
    assert digest(src)==digest(tmp)
    os.replace(tmp,dst)
print('Installed 4 frontend files and 3 updated tests; no backups created')
