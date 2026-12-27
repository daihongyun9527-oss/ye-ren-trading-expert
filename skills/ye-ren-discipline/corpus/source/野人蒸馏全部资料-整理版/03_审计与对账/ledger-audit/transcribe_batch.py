#!/usr/bin/env python3
"""Batch transcribe Quan Neng De Ye Ren videos by ledger number.
Usage: HF_HUB_OFFLINE=1 venv/bin/python transcribe_batch.py <num> [<num>...]
Skips numbers whose transcript file already exists. Prints one JSON line per item.
"""
import csv, json, os, subprocess, sys, tempfile, time, urllib.request, wave, datetime

BASE = os.path.expanduser('~/workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/hidden_files')
LEDGER = os.path.join(BASE, 'ledger-audit/ledger-1-1237.csv')

rows = {}
with open(LEDGER, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows[int(r['number'])] = r

def detail(vid):
    url = f'https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={vid}&aid=6383'
    out = subprocess.run(['curl', '-s', '--retry', '5', '--retry-all-errors',
                          '--connect-timeout', '20', '--max-time', '120',
                          '-H', 'Origin: https://open.douyin.com',
                          '-A', 'Mozilla/5.0', url],
                         check=True, capture_output=True, timeout=180)
    return json.loads(out.stdout.decode('utf-8'))

def download(url, dest):
    subprocess.run(['curl', '-sL', '--retry', '5', '--retry-all-errors',
                    '--connect-timeout', '20', '--max-time', '300',
                    '-A', 'Mozilla/5.0', '-e', 'https://www.douyin.com/',
                    '-o', dest, url], check=True, timeout=360)
    return os.path.getsize(dest)

def main():
    nums = [int(x) for x in sys.argv[1:]]
    todo = []
    for n in nums:
        path = os.path.join(BASE, f'{n}-transcript-whisper.md')
        if os.path.exists(path) and os.path.getsize(path) > 0:
            print(json.dumps({'n': n, 'status': 'skip_exists'}, ensure_ascii=False), flush=True)
        elif n not in rows or not rows[n]['video_id'].strip():
            print(json.dumps({'n': n, 'status': 'fail', 'reason': 'no_id_in_ledger'}, ensure_ascii=False), flush=True)
        else:
            todo.append(n)
    if not todo:
        return
    import numpy as np
    from faster_whisper import WhisperModel
    t0 = time.time()
    model = WhisperModel('small', device='cpu', compute_type='int8')
    print(json.dumps({'status': 'model_loaded', 'sec': round(time.time()-t0)}), flush=True)
    for n in todo:
        r = rows[n]
        vid = r['video_id'].strip()
        path = os.path.join(BASE, f'{n}-transcript-whisper.md')
        result = {'n': n, 'id': vid}
        try:
            ok = False
            for attempt in (1, 2):
                d = detail(vid)
                a = d.get('aweme_detail') or {}
                if str(a.get('aweme_id')) != vid:
                    result.update(status='fail', reason='detail_id_mismatch')
                    break
                ct = a.get('create_time') or 0
                pub = datetime.datetime.fromtimestamp(ct, datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
                ledger_pub = (r['published'] or '').strip()
                if ledger_pub and pub[:10] != ledger_pub[:10]:
                    result.update(status='fail', reason=f'date_mismatch ledger={ledger_pub} api={pub}')
                    break
                desc = (a.get('desc') or '').strip()
                dur_ms = a.get('duration') or 0
                urls = (((a.get('video') or {}).get('play_addr') or {}).get('url_list') or [])
                if not urls:
                    result.update(status='fail', reason='no_play_url')
                    break
                with tempfile.TemporaryDirectory(prefix=f'yr{n}_') as td:
                    mp4 = os.path.join(td, 'v.mp4')
                    size = download(urls[0], mp4)
                    wav = os.path.join(td, 'a.wav')
                    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp4,
                                    '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', wav],
                                   check=True, timeout=300)
                    with wave.open(wav, 'rb') as w:
                        raw = w.readframes(w.getnframes())
                    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                    t1 = time.time()
                    segments, info = model.transcribe(audio, language='zh')
                    segs = list(segments)
                    took = round(time.time() - t1)
                wdur = round(info.duration, 1)
                if dur_ms and abs(wdur - dur_ms/1000) > 2:
                    result.update(status='retry', reason=f'duration_mismatch whisper={wdur} api={dur_ms/1000}')
                    if attempt == 2:
                        result['status'] = 'fail'
                    continue
                title = desc.split('#')[0].strip() or r['title'] or '（无标题）'
                likes = (a.get('statistics') or {}).get('digg_count', r['likes'])
                mm, ss = divmod(int(round(dur_ms/1000)), 60)
                lines = []
                lines.append(f'# {n} 逐字稿（Whisper small 转写）\n')
                lines.append(f'- 视频：第 {n} 条“{title}”，ID {vid}，{pub}，{mm:02d}:{ss:02d}，点赞 {likes}')
                lines.append(f'- 音频来源：Embed 通道直链下载——GET https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={vid}&aid=6383，请求头 Origin: https://open.douyin.com、无 Cookie、无签名；取 play_addr.url_list 首条下载（{size:,} 字节），直链现取现下')
                lines.append(f'- 转写：本地 Whisper small（~/workspace/tools/venv-transcribe，HF_HUB_OFFLINE=1），转写 {took} 秒，检出语言 {info.language}、时长 {wdur} 秒（接口时长 {dur_ms/1000:.1f} 秒）')
                lines.append('- 说明：只写 Whisper 听到的内容，未做顺滑改写；低置信片段标 [待核对]；画面上的数字/文字为视觉层、非口播，不在此冒充口播\n')
                lines.append('## 转写全文（带时间戳）\n')
                if segs:
                    for s in segs:
                        mark = ' [待核对]' if getattr(s, 'avg_logprob', 0) < -1.0 else ''
                        lines.append(f'[{s.start:06.1f}-{s.end:06.1f}] {s.text.strip()}{mark}')
                else:
                    lines.append('（未检出口播）')
                lines.append('\n## 原始转写全文\n')
                lines.append(''.join(s.text for s in segs).strip() or '（未检出口播）')
                lines.append('')
                tmp = path + '.tmp'
                with open(tmp, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(lines))
                os.replace(tmp, path)
                result.update(status='ok', title=title, published=pub, dur=wdur,
                              segs=len(segs), chars=sum(len(s.text) for s in segs))
                ok = True
                break
            if not ok and result.get('status') not in ('fail',):
                result.setdefault('status', 'fail')
        except Exception as e:
            result.update(status='fail', reason=f'{type(e).__name__}: {e}'[:300])
        print(json.dumps(result, ensure_ascii=False), flush=True)

if __name__ == '__main__':
    main()
