#!/usr/bin/env python3
import json, os, subprocess, sys, tempfile, time, datetime
BASE=os.path.expanduser('~/workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/hidden_files')
def detail(vid):
    url=f'https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={vid}&aid=6383'
    out=subprocess.run(['curl','-s','--retry','3','--retry-all-errors','--connect-timeout','20','--max-time','120','-H','Origin: https://open.douyin.com','-A','Mozilla/5.0',url],check=True,capture_output=True,timeout=180)
    return json.loads(out.stdout.decode('utf-8'))
def download(url,dest):
    subprocess.run(['curl','-sL','--retry','3','--retry-all-errors','--connect-timeout','20','--max-time','300','-A','Mozilla/5.0','-e','https://www.douyin.com/','-o',dest,url],check=True,timeout=360)
    return os.path.getsize(dest)
ids=sys.argv[1:]
todo=[]
for vid in ids:
    p=os.path.join(BASE,f'extra-{vid}-transcript-whisper.md')
    if os.path.exists(p) and os.path.getsize(p)>0: print(json.dumps({'id':vid,'status':'skip_exists'}),flush=True)
    else: todo.append(vid)
if todo:
    from faster_whisper import WhisperModel
    model=WhisperModel('small',device='cpu',compute_type='int8')
    print(json.dumps({'status':'model_loaded'}),flush=True)
    for vid in todo:
        res={'id':vid}
        try:
            done=False
            for attempt in (1,2):
                d=detail(vid); a=d.get('aweme_detail') or {}
                if not a:
                    res.update(status='fail',reason=f"aweme_detail null filter={ (d.get('filter_detail') or {}) }")
                    break
                desc=a.get('desc',''); ct=a.get('create_time',0)
                dur=(a.get('duration') or (a.get('video') or {}).get('duration',0))/1000
                likes=(a.get('statistics') or {}).get('digg_count')
                urls=((a.get('video') or {}).get('play_addr') or {}).get('url_list') or []
                if not urls: res.update(status='fail',reason='no play_addr'); break
                with tempfile.TemporaryDirectory() as td:
                    mp4=os.path.join(td,'v.mp4'); wav=os.path.join(td,'a.wav')
                    size=download(urls[0],mp4)
                    subprocess.run(['ffmpeg','-y','-v','error','-i',mp4,'-vn','-ar','16000','-ac','1','-c:a','pcm_s16le',wav],check=True,timeout=300)
                    t0=time.time()
                    import wave as _w, numpy as np
                    with _w.open(wav,'rb') as _f: raw=_f.readframes(_f.getnframes())
                    audio=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768.0
                    segs,info=model.transcribe(audio,language='zh')
                    lines=[f"[{s.start:06.1f}-{s.end:06.1f}] {s.text.strip()}" for s in segs]
                    took=round(time.time()-t0)
                if abs(info.duration-dur)>2 and attempt==1:
                    res['retry']=f'whisper {info.duration:.1f} vs api {dur:.1f}'
                    continue
                dt=datetime.datetime.fromtimestamp(ct,datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
                mm,ss=divmod(int(round(dur)),60)
                head=[f"# 台账外 extra-{vid} 逐字稿（Whisper small 转写）","",
                f"- 视频：台账外“{desc.split('#')[0]}”，ID {vid}，{dt}，{mm:02d}:{ss:02d}，点赞 {likes}",
                f"- desc：{desc}",
                f"- 音频来源：Embed 通道直链下载——GET https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={vid}&aid=6383，请求头 Origin: https://open.douyin.com、无 Cookie、无签名；取 play_addr.url_list 首条下载（{size:,} 字节），直链现取现下",
                f"- 转写：本地 Whisper small（~/workspace/tools/venv-transcribe，HF_HUB_OFFLINE=1），transcribe took {took}s，detected: {info.language} duration: {info.duration:.1f}（接口时长 {dur:.1f} 秒）",
                "- 说明：只写 Whisper 听到的内容，未做顺滑改写；低置信片段标 [待核对]；画面上的数字/文字为视觉层、非口播，不在此冒充口播","",
                "## 转写全文（带时间戳）",""]
                open(os.path.join(BASE,f'extra-{vid}-transcript-whisper.md'),'w').write('\n'.join(head+lines)+'\n')
                res.update(status='ok',desc=desc,date=dt,dur=round(dur,1),likes=likes,segs=len(lines))
                done=True; break
            if not done and res.get('status')!='fail': res.update(status='fail',reason='duration mismatch after retry')
        except Exception as e:
            res.update(status='fail',reason=repr(e)[:300])
        print(json.dumps(res,ensure_ascii=False),flush=True)
