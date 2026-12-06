import http.server,socketserver,os
os.chdir(os.environ.get('SRVDIR') or os.getcwd())
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def translate_path(self,path):
        p=super().translate_path(path)
        if not os.path.exists(p) and os.path.exists(p+'.html'): return p+'.html'
        return p
socketserver.TCPServer.allow_reuse_address=True
socketserver.TCPServer(('',8791),H).serve_forever()
