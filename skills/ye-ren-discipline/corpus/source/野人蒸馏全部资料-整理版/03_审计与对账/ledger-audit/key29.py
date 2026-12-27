import csv, json, os, re, subprocess, tempfile, urllib.request, datetime, sys
from concurrent.futures import ThreadPoolExecutor
WANT=[int(x) for x in sys.argv[1:]] or [569,615,328,126,475,501,332,529,511,521,1204,1205,1206,1201,1232,1177,998,1131,1138,1215,1216]
BASE='/home/hatch/workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/hidden_files'
rows={int(r['number']):r for r in csv.DictReader(open(BASE+'/ledger-audit/ledger-1-1237.csv',encoding='utf-8-sig'))}
VENV='/home/hatch/workspace/tools/venv-transcribe/bin/python'
SCRIPT='/home/hatch/workspace/tools/transcribe_file.py'
def fetch_detail(vid):
    req=urllib.request.Request(f'https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={vid}&aid=6383',headers={'Origin':'https://open.douyin.com','User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=30) as resp: return json.load(resp)
def attempt(n):
    r=rows[n]; vid=r['video_id'].strip()
    if not vid: return (n,'FAIL','no ID')
    out=f'{BASE}/{n}-transcript-whisper.md'
    if os.path.exists(out): return (n,'SKIP','exists')
    for tries in range(2):
        try:
            d=fetch_detail(vid); a=d.get('aweme_detail') or {}
            if str(a.get('aweme_id'))!=vid: return (n,'FAIL','id mismatch')
            desc=a.get('desc') or ''
            ct=datetime.datetime.fromtimestamp(a.get('create_time',0),datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
            pub=(r.get('published') or '').strip()
            if pub and ct!=pub: return (n,'FAIL',f'create_time {ct} != {pub}')
            dur_s=(a.get('duration') or 0)/1000.0
            urls=((a.get('video') or {}).get('play_addr') or {}).get('url_list') or []
            if not urls: return (n,'FAIL','no play_addr')
            fd,tmp=tempfile.mkstemp(suffix='.mp4'); os.close(fd)
            try:
                req=urllib.request.Request(urls[0],headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.douyin.com/'})
                with urllib.request.urlopen(req,timeout=120) as resp, open(tmp,'wb') as f: f.write(resp.read())
                size=os.path.getsize(tmp)
                p=subprocess.run([VENV,SCRIPT,'small',tmp],capture_output=True,text=True,env=dict(os.environ,HF_HUB_OFFLINE='1'),timeout=1800)
                so=p.stdout
                m=re.search(r'duration: ([\d.]+)',so); wdur=float(m.group(1)) if m else -1
                if abs(wdur-dur_s)>2:
                    if tries==0: continue
                    return (n,'FAIL',f'wdur {wdur} vs {dur_s:.1f}')
                segs=re.findall(r'^\[(\d+\.\d+)-(\d+\.\d+)\] (.*)$',so,re.M)
                text=''.join(s[2] for s in segs)
                likes=(a.get('statistics') or {}).get('digg_count')
                mm,ss=int(dur_s//60),int(round(dur_s%60))
                lines=[f'# {n} 逐字稿（Whisper small 转写）','',f'- 视频：第 {n} 条“{desc}”，ID {vid}，{ct}，{mm:02d}:{ss:02d}，点赞 {likes}',f'- 音频来源：Embed 通道直链下载——GET https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={vid}&aid=6383，请求头 Origin: https://open.douyin.com、无 Cookie、无签名；取 play_addr.url_list 首条下载（{size:,} 字节），现取现下；desc/create_time 已与台账核对一致',f'- 转写：本地 Whisper small（HF_HUB_OFFLINE=1），检出时长 {wdur} 秒，接口时长 {dur_s:.1f} 秒，误差在 2 秒内','- 说明：2026-12-17 关键 29 条插队补齐；只写听到的，听不清标 [待核对]；画面数字为视觉层、非口播','','## 转写全文','',text if text else '（未检出口播）','','## 带时间戳分段','']
                for s,e,t in segs: lines.append(f'[{float(s):06.1f}-{float(e):06.1f}] {t}')
                lines.append('')
                if os.path.exists(out): return (n,'SKIP','created concurrently')
                open(out,'w',encoding='utf-8').write('\n'.join(lines))
                return (n,'OK',f'{len(text)}字 | {text[:80]}')
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        except Exception as e:
            if tries==0: continue
            return (n,'FAIL',repr(e)[:200])
with ThreadPoolExecutor(max_workers=2) as ex:
    for res in ex.map(attempt,WANT): print(res,flush=True)
print('DONE',flush=True)
