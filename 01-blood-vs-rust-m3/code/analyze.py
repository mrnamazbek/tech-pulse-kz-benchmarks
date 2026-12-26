from pathlib import Path
from statistics import median,quantiles
import csv,sys
base=Path(sys.argv[1] if len(sys.argv)>1 else 'raw/control')
groups={}
golden=list(map(int,Path('expected/totals.txt').read_text().split()))
rows=[]
for directory in [Path('raw/original'),base]:
    for f in sorted(directory.glob('*.tsv')):
        if directory==base:
            block,name=f.stem.split('_',1)
        else:
            name='first_'+f.stem[:-1]
            block=str(int(f.stem[-1])-1)
        lines=f.read_text().splitlines()
        assert len(lines)==12
        for j,line in enumerate(lines):
            t=[int(x) for x in line.split()]
            assert len(t)==260 and t[0]==j and min(t[1:3])>0
            assert golden==t[3:]
            rows.append([name,block,j,*t[1:3]])
            if j:
                groups.setdefault(name,{}).setdefault(block,[]).append([t[1]/1e6,t[2]/1e6])
assert len(groups)==10 and all(len(v)==(2 if k.startswith('first_') else 8) for k,v in groups.items())
print('Matching iterations:',len(rows),'filter sum:',golden[0],'total:',sum(golden[1:]))
assert len(rows)==816 and golden[0]==31454198391120 and sum(golden[1:])==41941562609318
if __name__=='__main__':
    folder=Path(sys.argv[2] if len(sys.argv)>2 else '.')
    with (folder/'timings.csv').open('w') as fout:
        writer=csv.writer(fout)
        writer.writerow(['version','block','iteration_zero_is_warmup','filter_ns','group_ns'])
        writer.writerows(rows)
    with (folder/'summary.csv').open('w') as fout:
        writer=csv.writer(fout)
        writer.writerow(['version','kernel','n','median_ms','q1_ms','q3_ms','min_ms','max_ms','block_medians_ms'])
        for k,blocks in groups.items():
            for col,metric in enumerate(('filter','group')):
                x=[a[col] for values in blocks.values() for a in values]
                q=quantiles(x,n=4,method='inclusive')
                m=[median([a[col] for a in values]) for values in blocks.values()]
                writer.writerow([k,metric,len(x),*[round(n,7) for n in (median(x),q[0],q[2],min(x),max(x))],' '.join(map(str,m))])
