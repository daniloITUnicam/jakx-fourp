"""Verify the archive against the compiled local game and its language menu."""
import json
from pathlib import Path
import re
import struct
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import patch

runtime = Path(sys.argv[1])
data = runtime/'data'
src = data/'goal_src/jakx'
menu = (src/'pc/menu2/lobby-menu-data-pc.gc').read_text(encoding="utf-8").split('(define *language-options-pc*')[1].split('(define ')[0]
codes = (src/'pc/pckernel-impl.gc').read_text(encoding="utf-8").split('(defenum pc-language')[1].split('(custom 999)')[0]
langs = dict(re.findall(r'\(([\w-]+) (\d+)\)',codes))
options = re.findall(r'\(pc-language ([\w-]+)\)',menu)
assert {int(langs[name]) for name in options} == set(patch.LABELS)
with zipfile.ZipFile(sys.argv[2] if len(sys.argv)>2 else root/'dist/JakX-FourP.zip') as archive:
    assert not archive.testzip()
    assert archive.read('gk.exe') == (runtime/'gk.exe').read_bytes()
    for path in archive.namelist():
        assert not set(path.split('/')) & {'out','iso_data','decompiler_out','saves'}
        if path.endswith('.gc'):
            s=archive.read(path)
            assert not any(token in s for token in (b'[QA]', b'FOUR test4', b'*dm-frame*', b'DMT ~D'))
    for name in patch.FILES:
        assert archive.read('data/goal_src/jakx/'+name)==(src/name).read_bytes()
    for lang,labels in patch.LABELS.items():
        path = f'game/assets/jakx/text/fourp-{lang}.json'
        assert json.loads(archive.read("data/"+path))==dict(zip(['1900','1901'],labels))
        text=(data/f'out/jakx/iso/{lang}COMMON.TXT').read_bytes()
        base=struct.unpack_from('<I',text,4)[0]
        _,count,code,_,_,_,index,_=struct.unpack_from('<8I',text,base)
        assert lang==code
        ids=dict(struct.iter_unpack('<II',text[base+index:base+index+8*count]))
        assert ids[0x1900] != ids[0x1901]
print('OK: runtime, sources, archive contents, both compiled labels in',len(options),'languages')

