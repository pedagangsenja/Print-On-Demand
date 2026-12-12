import http.server, functools, re, sys
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p=path.split('?')[0].split('#')[0]
        m=re.match(r'^/product/([^/]+)/(.*)$',p)
        if m: p='/'+m.group(2) if m.group(2) else '/p-'+m.group(1)+'.html'
        elif p.startswith('/shop/'): p='/'+p[6:] if len(p)>6 else '/shop.html'
        return super().translate_path(p)
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),functools.partial(H,directory=sys.argv[2])).serve_forever()
