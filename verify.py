from pathlib import Path
from tempfile import TemporaryDirectory
from backup import backup
import subprocess,sys

with TemporaryDirectory() as temp:
    root=Path(temp);source=root/'source.txt';source.write_text('учебный тест',encoding='utf-8')
    one=backup(source,root/'copies');two=backup(source,root/'copies')
    assert one!=two and one.read_bytes()==two.read_bytes()==source.read_bytes()
    assert len((root/'copies'/'backup.log').read_text(encoding='utf-8').splitlines())==2
    result=subprocess.run([sys.executable,str(Path(__file__).with_name('backup.py')),str(root/'missing'),str(root/'bad')],capture_output=True,text=True)
    assert result.returncode==1 and not (root/'bad').exists()
    print('PASS: copies differ in name, content verified, two log entries, missing source exit=1 without output directory.')
