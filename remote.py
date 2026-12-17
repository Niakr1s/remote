import BaseHTTPServer, subprocess, urllib2, urllib, socket, re, htmlentitydefs, os

socket.setdefaulttimeout(1.5)

HTML = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font-family:sans-serif;padding:12px;background:#111;color:#fff}
#track{padding:14px;margin-bottom:10px;background:#1c1c1c;border-radius:10px;text-align:center;font-size:18px;color:#4ade80;min-height:24px;word-wrap:break-word;white-space:pre-line}
.row{display:flex;gap:8px;margin:8px 0}
button{flex:1;height:75px;font-size:20px;border-radius:10px;border:none;background:#2b2b2b;color:#fff}
button:active{background:#444}
</style></head><body>
<div id="track">Loading...</div>
<div class="row">
  <button onclick="cmd('/prev')">Prev</button>
  <button onclick="cmd('/play')">Play / Pause</button>
  <button onclick="cmd('/next')">Next</button>
</div>
<div class="row">
  <button onclick="cmd('/down')">Vol -</button>
  <button onclick="cmd('/up')">Vol +</button>
</div>
<script>
function cmd(p){var x=new XMLHttpRequest();x.open('GET',p);x.send();setTimeout(upd,400);}
function upd(){
  var x=new XMLHttpRequest();
  x.onreadystatechange=function(){if(x.readyState==4)document.getElementById('track').innerText=x.responseText||'Nothing playing';};
  x.open('GET','/now');x.send();
}
setInterval(upd,3000);upd();
</script>
</body></html>"""

ACTIONS = {
    "/prev": "libactivator.ipod.previous-track",
    "/play": "libactivator.ipod.toggle-playback",
    "/next": "libactivator.ipod.next-track",
    "/down": "libactivator.audio.decrease-volume",
    "/up":   "libactivator.audio.increase-volume",
}

NS = "schemas.xmlsoap.org"
SOAP_BODY = """<?xml version="1.0" encoding="utf-8"?>
<s:Envelope xmlns:s="http://%s/soap/envelope/" s:encodingStyle="http://%s/soap/encoding/">
  <s:Body>
    <u:GetPositionInfo xmlns:u="urn:schemas-upnp-org:service:AVTransport:1">
      <InstanceID>0</InstanceID>
    </u:GetPositionInfo>
  </s:Body>
</s:Envelope>""" % (NS, NS)

cached_port = "49559"

def unescape(s):
    def rep(m):
        g = m.group(1)
        if g.startswith('#x'): return unichr(int(g[2:], 16))
        if g.startswith('#'): return unichr(int(g[1:]))
        return unichr(htmlentitydefs.name2codepoint.get(g, 32))
    return re.sub(r'&(#x?[0-9a-fA-F]+|\w+);', rep, s).encode('utf-8', 'ignore')

def query_port(port):
    req = urllib2.Request("http://127.0.0.1:%s/dmr/AVTransport/control" % port, SOAP_BODY)
    req.add_header("Content-Type", 'text/xml; charset="utf-8"')
    req.add_header("SOAPAction", '"urn:schemas-upnp-org:service:AVTransport:1#GetPositionInfo"')
    xml = urllib2.urlopen(req).read()

    rel_m = re.search(r'<RelTime>(.*?)</RelTime>', xml)
    dur_m = re.search(r'<TrackDuration>(.*?)</TrackDuration>', xml)
    time_str = ""
    if rel_m and dur_m and dur_m.group(1) != "00:00:00":
        time_str = "\n[%s / %s]" % (rel_m.group(1), dur_m.group(1))
    elif rel_m and rel_m.group(1) != "00:00:00":
        time_str = "\n[%s]" % rel_m.group(1)

    meta_m = re.search(r'<TrackMetaData>(.*?)</TrackMetaData>', xml, re.S)
    if meta_m and meta_m.group(1).strip():
        meta = unescape(meta_m.group(1))
        title_m = re.search(r'<dc:title[^>]*>(.*?)</dc:title>', meta, re.S)
        artist_m = re.search(r'<upnp:artist[^>]*>(.*?)</upnp:artist>', meta, re.S)
        title = unescape(title_m.group(1)).strip() if title_m else ""
        artist = unescape(artist_m.group(1)).strip() if artist_m else ""
        if artist and title:
            return "%s - %s%s" % (artist, title, time_str)
        if title:
            return "%s%s" % (title, time_str)

    uri_m = re.search(r'<TrackURI>(.*?)</TrackURI>', xml, re.S)
    if uri_m and uri_m.group(1).strip():
        uri = urllib.unquote(unescape(uri_m.group(1)).strip())
        if uri.startswith("http://") or uri.startswith("https://"):
            return "%s%s" % (uri, time_str)
        parts = [p for p in uri.split("/") if p]
        fname = os.path.splitext(parts[-1])[0]
        fname = re.sub(r'^\d+[\.\-\s]+', '', fname)
        if len(parts) >= 3:
            artist = parts[-3]
            return "%s - %s%s" % (artist, fname, time_str)
        return "%s%s" % (fname, time_str)

    return ""

def get_now_playing():
    global cached_port
    if cached_port:
        try:
            return query_port(cached_port)
        except Exception:
            cached_port = None
    out = subprocess.Popen(["netstat", "-an"], stdout=subprocess.PIPE).communicate()[0]
    for port in re.findall(r'\*\.(\d+)\s+\*\.\*\s+LISTEN', out):
        if port not in ("22", "8080", "62078"):
            try:
                res = query_port(port)
                cached_port = port
                return res
            except Exception:
                pass
    return ""

class Handler(BaseHTTPServer.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def do_GET(self):
        if self.path in ACTIONS:
            subprocess.call(["activator", "send", ACTIONS[self.path]])
            self.send_response(200); self.end_headers()
        elif self.path == "/now":
            title = get_now_playing()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(title)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML)

BaseHTTPServer.HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
