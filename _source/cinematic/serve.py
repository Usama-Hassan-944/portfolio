from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import partial
import re
class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        self.byte_range=None
        range_header=self.headers.get('Range','')
        path=Path(self.translate_path(self.path))
        if range_header and path.is_file():
            size=path.stat().st_size
            m=re.fullmatch(r'bytes=(\d+)-(\d*)',range_header)
            if m and int(m[1])<size:
                start,end=int(m[1]),min(size-1,int(m[2] or size-1))
                if end>=start:
                    self.send_response(206);self.send_header('Content-Type',self.guess_type(str(path)));self.send_header('Content-Length',str(end-start+1));self.send_header('Content-Range',f'bytes {start}-{end}/{size}');self.send_header('Accept-Ranges','bytes');self.end_headers()
                    f=path.open('rb');f.seek(start);self.byte_range=end-start+1;return f
        return super().send_head()
    def copyfile(self,src,out):
        if self.byte_range is None:return super().copyfile(src,out)
        remaining=self.byte_range
        while remaining:
            data=src.read(min(65536,remaining))
            if not data:break
            out.write(data);remaining-=len(data)
server=ThreadingHTTPServer(('127.0.0.1',8826),partial(Handler,directory='cinematic-preview'))
server.serve_forever()
