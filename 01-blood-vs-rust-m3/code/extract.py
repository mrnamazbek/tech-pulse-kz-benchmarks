"""Extract the two timed loops from Apple arm64 Mach-O executables with Xcode CLT."""
from pathlib import Path
import re,sys,subprocess
out=Path(sys.argv[1])
out.mkdir(exist_ok=True)
for name in ['blood','rust_yes_yes','slice_sink','rust_no_no','no_input','no_sink','slice','array']:
    cmd=['xcrun','llvm-objdump','--no-show-raw-insn','--disassemble','work/'+name]
    lines=subprocess.check_output(cmd,text=True).splitlines()
    found=[i for i,s in enumerate(lines) if re.search(r'\badds?\s+.*lsr #8$',s)]
    if len(found)<2:
        print('Inspect manually:',name)
        continue
    i,j=found[:2]
    snippet=lines[i-6:i+5]+['']+lines[j-9:j+7]
    if name.startswith('rust') or name=='no_input':
        for s in lines[j-7:j+2]:
            m=re.search(r'b.hs\s+0x([a-f0-9]+)',s)
            if m:
                start=next(i for i,l in enumerate(lines) if l.startswith(m[1]+':'))
                snippet+=['']+lines[start:start+4]
    (out/(name+'.txt')).write_text('\n'.join(snippet)+'\n')
