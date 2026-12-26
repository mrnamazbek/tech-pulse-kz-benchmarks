"""Regenerate the three figures from the validated CSVs, without timing any code."""
import csv, sys
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

base = Path(sys.argv[1] if len(sys.argv)>1 else '.')
out = base / 'images'
out.mkdir(exist_ok=True)
with (base / 'summary.csv').open() as f:
    data = {(r['version'],r['kernel']):r for r in csv.DictReader(f)}
with (base / 'timings.csv').open() as f:
    raw = [r for r in csv.DictReader(f) if int(r['iteration_zero_is_warmup'])]
ink,quiet,grid = '#10273c','#405973','#d3dee6'
teal,orange,blue = '#00796c','#ab4015','#2759ae'
def fmt(x, n=3):
    return f'{float(x):.{n}f}'.replace('.',',')
def header(number, title, subtitle, height):
    f = plt.figure(figsize=(11,height), facecolor='white')
    def top(y, s, size, **kw):
        f.text(.042,1-y/height,s,fontsize=size,va='top',**kw)
    top(.25,'TECH PULSE KZ     /     LAB     +     0'+number,11,weight='bold',color=teal)
    top(.58,title,21,weight='bold',color=ink)
    top(1.05,subtitle,12,color=quiet)
    return f
def finish(f,name,note):
    f.text(.042,.22/f.get_figheight(),note,fontsize=11,color=quiet,va='bottom')
    for ext in ['png','svg']:
        f.savefig(out/(name+'.'+ext),dpi=180,metadata={'Date':None} if ext=='svg' else {})
    plt.close(f)
def axis(a, dim):
    a.set_axisbelow(True)
    a.grid(axis=dim,color=grid,lw=.9)
    a.tick_params(length=0,pad=8,labelsize=12,colors=quiet)
    for s in a.spines.values():
        s.set_visible(False)
    getattr(a,dim+'axis').set_major_formatter(FuncFormatter(lambda v,_:('%g'%v).replace('.',',')))
def first():
    f=header('1','Два прохода по 10 млн строк','Первая серия   /   Время в мс, меньше — лучше. У панелей разные шкалы.',6.1)
    for j,(kernel,caption,limits,ticks) in enumerate([
            ('filter','SUM с фильтром',(26,36),range(26,37,2)),
            ('group','SUM по 256 ключам',(2.5,5.5),[2.5,3,3.5,4,4.5,5,5.5])]):
        a=f.add_axes([.19,.505-.34*j,.62,.21])
        axis(a,'x')
        a.set_xlim(*limits)
        a.set_xticks(list(ticks))
        a.set_ylim(-.55,1.55)
        a.set_yticks([1,0],['Blood','Rust · Vec'])
        a.text(-.235,1.14,caption,transform=a.transAxes,weight='bold',fontsize=14)
        a.text(1.2,1.14,'Медиана',transform=a.transAxes,ha='right',color=quiet,fontsize=11)
        for k,(version,c,marker) in enumerate([('first_blood',teal,'o'),('first_rust',orange,'s')]):
            xs=sorted(int(r[kernel+'_ns'])/1e6 for r in raw if r['version']==version)
            ys=[1-k+((i*7)%11-5)*.055 for i in range(len(xs))]
            a.scatter(xs,ys,s=40,marker=marker,color=c,alpha=.6,edgecolor='white',linewidth=.5)
            m=float(data[version,kernel]['median_ms'])
            a.plot([m,m],[1-k-.38,1-k+.38],color=ink,lw=2.5)
            a.text(1.2,1-k,fmt(m),transform=a.get_yaxis_transform(),ha='right',va='center',
                   color=c,fontsize=16,weight='bold')
    finish(f,'01-first','Каждый маркер — один из 22 замеров. Вертикальная черта — медиана. Разброс по высоте условный.')
def variants():
    f=header('2','Что изменилось в группировке','Контрольная серия   /   Время в мс, меньше — лучше. По 88 замеров на вариант.',7.25)
    a=f.add_axes([.405,.155,.415,.59])
    axis(a,'x')
    keys=['rust_yes_yes','no_input','rust_no_no','slice','slice_sink','no_sink','array','blood']
    labels=['Rust · исходный Vec','Vec · без входного black_box','Vec · оба флага выключены','Vec · индексация через slice',
            'Vec · black_box среза','Vec · без выходного black_box','Rust · массив [u64; 256]','Blood · Vec']
    a.set_yticks(range(8),labels)
    a.set_ylim(7.6,-.6)
    low=min(float(data[key,'group']['q1_ms']) for key in keys)
    high=max(float(data[key,'group']['q3_ms']) for key in keys)
    if low>2.75 and high<5.32:
        a.set_xlim(2.75,5.32)
        a.set_xticks([3,3.5,4,4.5,5])
    a.text(1.32,1.035,'Медиана',transform=a.transAxes,ha='right',color=quiet,fontsize=11)
    for i,key in enumerate(keys):
        r=data[key,'group']
        q1,m,q3=[float(r[x+'_ms']) for x in ['q1','median','q3']]
        c,mark={'blood':(teal,'o'),'array':(blue,'D')}.get(key,(orange,'s'))
        a.plot([q1,q3],[i,i],lw=4,color=c)
        a.plot(m,i,marker=mark,ms=11,mec='white',mew=1.6,color=c)
        a.text(1.32,i,fmt(m),transform=a.get_yaxis_transform(),ha='right',va='center',
               color=c,fontsize=14,weight='bold')
    finish(f,'02-variants','Отрезок охватывает центральные 50% замеров (Q1–Q3). Маркер — медиана. Крайние значения в CSV.')
def blocks():
    b,r = [list(map(float,data[key,'group']['block_medians_ms'].split())) for key in ['blood','array']]
    wins = [sum(i < j for i,j in zip(x,y)) for x,y in [(b,r),(r,b)]]
    title = 'Blood и массив Rust выиграли по 4 блока' if wins == [4,4] else f'Блоки с меньшим временем · Blood {wins[0]}, Rust {wins[1]}'
    f=header('3',title,'Группировка   /   Медиана 11 замеров в каждом процессе, мс. Ниже — лучше.',6.5)
    a=f.add_axes([.102,.205,.838,.485])
    axis(a,'y')
    a.set_xlim(.78,8.22)
    times=b+r+list(map(float,data['rust_yes_yes','group']['block_medians_ms'].split()))
    if min(times)>2.72 and max(times)<5.15:
        a.set_ylim(2.72,5.15)
    a.set_xticks(range(1,9))
    a.set_xlabel('Блок',color=quiet,fontsize=12,labelpad=7)
    ys={}
    for key,name,col,mark,style in [('rust_yes_yes','Rust · Vec',orange,'s','--'),('blood','Blood',teal,'o','-'),('array','Rust · [u64; 256]',blue,'D',':')]:
        ys[key]=list(map(float,data[key,'group']['block_medians_ms'].split()))
        a.plot(range(1,9),ys[key],label=name,color=col,marker=mark,lw=2.5,ms=9,ls=style,mec='white',mew=1)
    a.legend(loc='lower left',bbox_to_anchor=(-.05,1.015),ncol=3,frameon=False,fontsize=13)
    finish(f,'03-blocks','В каждом блоке порядок запуска сдвигался на одну позицию. Показаны 3 из 8 вариантов.')
with mpl.rc_context({'font.family':'DejaVu Sans','text.color':ink,'svg.hashsalt':'tpk','savefig.bbox':None}):
    first()
    variants()
    blocks()
