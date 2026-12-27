import json,csv,os,datetime
BASE=os.path.expanduser('~/workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/hidden_files/ledger-audit')
cards=json.load(open(f'{BASE}/scratch/cards151.json'))
def bj(c): return datetime.datetime.fromtimestamp(c['create_time'],datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
mapping={}
for n in range(66,93): mapping[n]=n+85          # 151-177
for n in range(96,100): mapping[n]=n+90         # 186-189
for n in range(101,106): mapping[n]=n+90        # 191-195
for n in range(109,121): mapping[n]=n+89        # 198-209, 108推定空位
rows=json.load(open(f'{BASE}/ledger-1-1237.json'))
by={int(r['number']):r for r in rows}
done=[]
for n,pos in sorted(mapping.items()):
    c=cards[str(pos)]; r=by[n]
    assert not r['video_id'], (n,r)
    r['title']=c['desc']; r['video_id']=c['id']; r['published']=bj(c)
    r['likes']=str(c['likes']); r['source']='alignment_2026-12-17_r2'; r['status']='有ID'
    done.append((n,pos,c))
# anchors check
anchors={93:179,94:184,95:185,100:190,106:196,107:197,121:210,126:215,130:219}
for n,pos in anchors.items():
    assert by[n]['video_id']==cards[str(pos)]['id'], (n,pos,by[n]['video_id'],cards[str(pos)]['id'])
print('anchors ok',anchors)
json.dump(rows,open(f'{BASE}/ledger-1-1237.json','w'),ensure_ascii=False,indent=1)
with open(f'{BASE}/ledger-1-1237.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['number','title','video_id','published','likes','has_transcript','source','ledger_line','status'])
    w.writeheader(); w.writerows(rows)
with_id=sum(1 for r in rows if r['video_id']); without=[int(r['number']) for r in rows if not r['video_id']]
print('backfilled',len(done),'with_id',with_id,'without',without)
stats=json.load(open(f'{BASE}/audit-stats.json')); s=stats['stats']
s['with_id']=with_id; s['without_id']=len(without); s['unique_ids']=len({r['video_id'] for r in rows if r['video_id']})
s['with_title']=sum(1 for r in rows if r['title']); s['with_date']=sum(1 for r in rows if r['published'])
s['with_likes']=sum(1 for r in rows if r['likes']); s['no_ledger_entry']=sum(1 for r in rows if r['status']=='底稿无条目')
def ranges(nums):
    out=[]
    for n in nums:
        if out and n==out[-1][1]+1: out[-1][1]=n
        else: out.append([n,n])
    return out
s['missing_id_ranges']=ranges(without)
for k,(a,b) in {'1-140':(1,140),'141-390':(141,390),'391-623':(391,623),'624-813':(624,813),'814-873':(814,873),'874-1076':(874,1076),'1077-1237':(1077,1237)}.items():
    seg=[r for r in rows if a<=int(r['number'])<=b]; d=s['segments'][k]
    d['with_id']=sum(1 for r in seg if r['video_id']); d['with_title']=sum(1 for r in seg if r['title'])
    d['with_date']=sum(1 for r in seg if r['published']); d['with_likes']=sum(1 for r in seg if r['likes'])
extras=[178,180,181,182,183]
s['alignment_2026_12_17_r2']={'cards':'151-220','backfilled':len(done),
 'ranges':'66-92,96-99,101-105,109-120','number_108':'推定空位(底稿窗口二十三:第108条重数为第109条;108-120共13编号仅12张卡),未回填',
 'extra_cards_not_in_ledger':[{'pos':p,'id':cards[str(p)]['id'],'title':cards[str(p)]['desc'],'time':bj(cards[str(p)])} for p in extras],
 'note':'181置顶/182回复/183 9月12日周末底稿有观看记录但编号体系未纳入,与94号两ID冲突相关;178短线十死0生/180止损纪律底稿未见编号记录'}
json.dump(stats,open(f'{BASE}/audit-stats.json','w'),ensure_ascii=False,indent=1)
lines=['','## 缺ID对齐回填第二轮（2026-12-17，编号66–120）','',
'主页第151–220张清单对齐：编号66–92=第151–177张；第178张「说下短线交易十死0生」为台账外卡片；93=第179张、94=第184张、95=第185张（锚点核对一致），其间第180张「干货，短线的止损纪律」、181张「置顶了视频」、182张「回复评论区搞笑的问题」、183张「会见到37开头 9月12日周末复盘」为台账外卡片（181–183底稿窗口十八/二十有观看记录但编号体系未纳入，与94号两ID冲突相关，未编号、未回填，待总复核）；96–99=第186–189张，100=第190张，101–105=第191–195张，106=第196张，107=第197张（锚点一致）；108–120共13个编号仅12张卡（第198–209张），底稿窗口二十三记「第108条重数为第109条」，推定108为空位，109–120=第198–209张回填、108未回填待总复核；121=第210张锚点一致。本轮回填48条，台账有ID增至1230。以下均经detail接口核对desc/create_time（北京时间）。','']
for n,pos,c in done:
    lines.append(f"- {n}（主页第{pos}张）「{c['desc']}」ID {c['id']}（https://www.douyin.com/video/{c['id']}），{bj(c)}，时长 {round(c['duration_ms']/1000)} 秒，点赞 {c['likes']}。detail 接口 desc/create_time 已核对。")
lines.append('')
path=os.path.expanduser('~/workspace/全能的野人蒸馏工作底稿.md')
txt=open(path).read()
assert '缺ID对齐回填第二轮' not in txt
marker='\n## 待核对事项'
assert marker in txt
txt=txt.replace(marker,'\n'+'\n'.join(lines)+marker,1)
open(path,'w').write(txt)
print('ledger section appended')
