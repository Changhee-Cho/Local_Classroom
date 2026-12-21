from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
import json, mimetypes, threading, webbrowser, time, os

ROOT = Path(__file__).resolve().parent
STATE = ROOT / '학습기록.json'
CONFIG = ROOT / '강의경로.json'
VIDEO_EXT = {'.mp4','.m4v','.webm','.ogv','.mov'}
mimetypes.add_type('video/mp4', '.m4v')

def load_state():
    try: return json.loads(STATE.read_text(encoding='utf-8'))
    except (OSError, ValueError): return {}

def roots():
    try:
        data=json.loads(CONFIG.read_text(encoding='utf-8'))
        values=data.get('roots',[]) if isinstance(data,dict) else data
        result=[]
        for value in values:
            if isinstance(value,dict) and value.get('relative'): result.append((ROOT/ value['path']).resolve())
            else: result.append(Path(value.get('path') if isinstance(value,dict) else value).expanduser().resolve())
        return result
    except (OSError, ValueError, TypeError): return []

def hidden():
    try:
        data=json.loads(CONFIG.read_text(encoding='utf-8'))
        return set(data.get('hidden',[])) if isinstance(data,dict) else set()
    except (OSError, ValueError, TypeError): return set()

def lesson_order():
    try:
        data=json.loads(CONFIG.read_text(encoding='utf-8'))
        return list(data.get('lesson_order',[])) if isinstance(data,dict) else []
    except (OSError, ValueError, TypeError): return []

def save_config(rs, hs, order=None):
    saved=[]
    for p in rs:
        try:
            rel=Path(os.path.relpath(p,ROOT))
            saved.append({'path':rel.as_posix(),'relative':True})
        except ValueError: saved.append({'path':str(p),'relative':False})
    CONFIG.write_text(json.dumps({'roots':saved,'hidden':sorted(hs),'lesson_order':lesson_order() if order is None else order},ensure_ascii=False,indent=2),encoding='utf-8')

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass
    def handle_error(self, request, client_address): pass
    def do_GET(self):
        if self.path == '/api/courses':
            items=[]
            folders=[]
            for idx, root in enumerate(roots()):
              if root.is_dir():
                folders.append({'index':idx,'path':str(root),'name':root.name})
                for p in root.rglob('*'):
                    if p.is_file() and p.suffix.lower() in VIDEO_EXT:
                        rel=p.relative_to(root).as_posix(); prefix=p.stem.split('_',1)[0].split('.',1)[0]
                        num=int(prefix) if prefix.isdigit() else 999999
                        folder=p.parent.relative_to(root).as_posix()
                        items.append({'id':f'{idx}:{rel}','name':p.stem,'folder':(root.name+('/'+folder if folder!='.' else '')),'group':f'{idx}:{p.parent.relative_to(root).as_posix()}','order':num,'file':rel,'root':idx,'size':p.stat().st_size})
            items.sort(key=lambda x:(x['root'],x['group'].casefold(),x['order'],x['name'].casefold()))
            hidden_ids=hidden(); items=[x for x in items if x['id'] not in hidden_ids]
            return self.reply(200, {'courses':items,'state':load_state(),'folders':folders,'lesson_order':lesson_order()})
        if self.path.startswith('/media/'):
            try:
                key=unquote(self.path[7:].split('?',1)[0]); idx_s,rel=key.split('/',1); root=roots()[int(idx_s)]; p=(root/rel).resolve()
            except (ValueError,IndexError): return self.send_error(404)
            if not p.is_relative_to(root) or not p.is_file(): return self.send_error(404)
            return self.stream(p)
        return super().do_GET()
    def do_POST(self):
        if self.path not in ('/api/state','/api/roots','/api/browse','/api/remove','/api/shutdown','/api/shortcut','/api/order'): return self.send_error(404)
        try:
            n=int(self.headers.get('Content-Length','0')); data=json.loads(self.rfile.read(n)) if n else {}
            if self.path=='/api/shutdown':
                self.reply(200, {'ok':True})
                threading.Thread(target=self.server.shutdown,daemon=True).start()
                return
            if self.path=='/api/order':
                order=data.get('order',[])
                if not isinstance(order,list) or any(not isinstance(x,str) for x in order): return self.reply(400, {'error':'잘못된 강의 순서입니다.'})
                save_config(roots(),hidden(),order)
                return self.reply(200, {'ok':True})
            if self.path=='/api/shortcut':
                import tkinter as tk
                from tkinter import filedialog
                win=tk.Tk(); win.withdraw(); win.attributes('-topmost',True)
                try: chosen=filedialog.asksaveasfilename(parent=win,title='Local Classroom 바로가기 저장',initialdir=str(ROOT),initialfile='Local Classroom 바로가기.bat',defaultextension='.bat',filetypes=[('Windows 바로가기 배치 파일','*.bat')])
                finally: win.destroy()
                if not chosen: return self.reply(200, {'cancelled':True})
                dest=Path(chosen); relative=ROOT.relative_to(ROOT.anchor).as_posix().replace('/','\\')
                letters=' '.join('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
                script='@echo off\r\nchcp 65001 >nul\r\nfor %%D in ('+letters+') do (\r\n  if exist "%%D:\\'+relative+'\\시작.bat" (\r\n    start "" "%%D:\\'+relative+'\\시작.bat"\r\n    exit /b 0\r\n  )\r\n)\r\necho Local Classroom USB를 찾을 수 없습니다.\r\npause\r\n'
                dest.write_text(script,encoding='utf-8')
                return self.reply(200, {'ok':True,'portable':True})
            if self.path=='/api/browse':
                import tkinter as tk
                from tkinter import filedialog
                win=tk.Tk(); win.withdraw(); win.attributes('-topmost',True)
                try: chosen=filedialog.askdirectory(parent=win,title='강의 동영상 폴더 선택',mustexist=True)
                finally: win.destroy()
                if not chosen: return self.reply(200, {'cancelled':True})
                p=Path(chosen).resolve(); rs=roots()
                if p not in rs: rs.append(p); save_config(rs,hidden())
                return self.reply(200, {'ok':True})
            if self.path=='/api/roots':
                p=Path(data.get('path','').strip()).expanduser().resolve()
                if not p.is_dir(): return self.reply(400, {'error':'폴더를 찾을 수 없습니다.'})
                rs=roots()
                if p not in rs: rs.append(p); save_config(rs,hidden())
                return self.reply(200, {'ok':True})
            if self.path=='/api/remove':
                rs=roots(); hs=hidden(); order=lesson_order()
                if data.get('kind')=='course': hs.add(data['id'])
                elif data.get('kind')=='folder':
                    idx=int(data['index'])
                    if 0<=idx<len(rs): rs.pop(idx)
                    hs=set()
                    remapped=[]
                    for key in order:
                        prefix,sep,rel=key.partition(':')
                        if not sep or not prefix.isdigit(): remapped.append(key)
                        elif int(prefix)==idx: continue
                        else: remapped.append(f'{int(prefix)-1 if int(prefix)>idx else int(prefix)}:{rel}')
                    order=remapped
                elif data.get('kind')=='all': rs=[]; hs=set(); order=[]
                save_config(rs,hs,order)
                return self.reply(200, {'ok':True})
            if data.get('action')=='reset': state={}
            else:
                state=load_state(); key=data['id']; pos=max(0,float(data.get('position',0))); duration=max(0,float(data.get('duration',0)))
                done=bool(data.get('completed')) or (duration>0 and pos/duration>=.9)
                state[key]={'position':0 if done else pos,'duration':duration,'completed':done,'updated':time.time()}
            STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
            self.reply(200, {'ok':True})
        except Exception as e: self.reply(400, {'error':str(e)})
    def reply(self, code, obj):
        b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def stream(self,p):
        size=p.stat().st_size; start=0; end=size-1; h=self.headers.get('Range')
        if h:
            try:
                a,b=h.removeprefix('bytes=').split('-',1); start=int(a) if a else max(0,size-int(b)); end=min(end,int(b)) if a and b else end
                if start>end or start>=size: raise ValueError()
            except ValueError: self.send_error(416); return
        length=end-start+1; self.send_response(206 if h else 200); self.send_header('Content-Type',mimetypes.guess_type(p.name)[0] or 'application/octet-stream'); self.send_header('Accept-Ranges','bytes'); self.send_header('Content-Length',str(length))
        if h: self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.end_headers()
        if self.command=='HEAD': return
        with p.open('rb') as f:
            f.seek(start); remaining=length
            while remaining:
                chunk=f.read(min(1024*1024,remaining))
                if not chunk: break
                try: self.wfile.write(chunk)
                except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError,OSError): break
                remaining-=len(chunk)

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
    url='http://127.0.0.1:8765/'
    print('USB 강의실 실행 중:',url); print('종료하려면 이 창에서 Ctrl+C를 누르세요.')
    threading.Timer(1,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
