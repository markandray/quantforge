"""Local QuantForge historical data bridge. Python 3.9+, curl."""
import json, math, re, subprocess, time, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, parse_qs, urlsplit
from zoneinfo import ZoneInfo

def history(symbol):
    if not re.fullmatch(r'[A-Z0-9^][A-Z0-9.^=\-]{0,29}', symbol):
        raise ValueError('Enter a Yahoo Finance symbol such as NVDA or BRK-B.')
    url = 'https://query1.finance.yahoo.com/v8/finance/chart/' + quote(symbol,safe='') + '?range=10y&interval=1d'
    response = subprocess.run(['curl','-q','-sS','--max-time','18','-A','Mozilla/5.0',url],capture_output=True,check=True)
    chart = json.loads(response.stdout)['chart']
    if not chart.get('result'):
        raise ValueError('No history found. Check the symbol and exchange suffix.')
    data = chart['result'][0]
    meta = data['meta']
    zone = ZoneInfo(meta['exchangeTimezoneName'])
    session = meta['currentTradingPeriod']['regular']
    adjusted = data['indicators'].get('adjclose')
    if not adjusted:
        raise ValueError('Adjusted prices unavailable for this ticker.')
    rows = {}
    for ts,p in zip(data['timestamp'],adjusted[0]['adjclose']):
        if ts >= session['start'] and time.time() < session['end']:
            continue
        if p and p>0 and math.isfinite(p):
            rows[datetime.fromtimestamp(ts,zone).date().isoformat()] = p
    if len(rows)<125:
        raise ValueError('At least 125 sessions with adjusted closes are required.')
    return dict(rows=sorted(rows.items()),currency=meta['currency'])

class QuantForge(BaseHTTPRequestHandler):
    def send(self,code,content,mime='application/json'):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.headers.get('Host') != '127.0.0.1:'+str(self.server.server_port):
            return self.send_error(403)
        path=urlsplit(self.path)
        if path.path=='/':
            return self.send(200,Path(__file__).with_name('QuantForge.html').read_bytes(),'text/html; charset=utf-8')
        if path.path!='/history' or self.headers.get('X-QuantForge')!='1':
            return self.send_error(404)
        try:
            result=history(parse_qs(path.query).get('ticker',[''])[0])
        except (json.JSONDecodeError,KeyError,IndexError,TypeError,OSError,subprocess.SubprocessError):
            return self.send(502,b'{"error":"Yahoo Finance unavailable or rate limited. Check your connection and retry later."}')
        except ValueError as exc:
            return self.send(400,json.dumps(dict(error=str(exc))).encode())
        self.send(200,json.dumps(result).encode())

if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',0),QuantForge) as server:
        url=f'http://127.0.0.1:{server.server_port}/#backtest'
        print('QuantForge is running at',url,'\nPress Control-C to stop.',flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
