"""Eight rotated blocks, one process per implementation per block."""
from pathlib import Path
import subprocess,sys
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=False)
order=['blood','rust_yes_yes','slice_sink','rust_no_no','no_input','no_sink','slice','array']
golden=Path('expected/totals.txt').read_text().split()
assert len(golden)==257
for block in range(len(order)):
    run=order[block:]+order[:block]
    print(block,*run,flush=True)
    for k in run:
        result=subprocess.run([f'work/{k}'],stdout=subprocess.PIPE,check=True,timeout=30)
        lines=result.stdout.decode('ascii').splitlines()
        assert len(lines)==12
        for i,line in enumerate(lines):
            fields=line.split()
            assert fields[3:]==golden and int(fields[0])==i and min(map(int,fields[1:3]))>0,(block,k,i)
        (out/f'{block}_{k}.tsv').write_bytes(result.stdout)
