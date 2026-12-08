#!/usr/bin/env python3
"""Fail closed on common private fields and unreviewed content. Never log matched text."""
import argparse, hashlib, html, json, re, sys, unicodedata
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit

CHECKS = {
 'email':r'[\w.!#$%&\x27*+/=?^\x60{|}~-]+@[\w.-]+\.[a-zA-Z]{2,}',
 'jp-phone':r'(?<![\d.])(?:0(?:[5789]0|120|800|[1-9]|[1-9]\d{1,3})[-‐–ー\s]\d{1,4}[-‐–ー\s]\d{3,4}|0[5789]0\d{8}|0(?:120\d{6}|800\d{7})|\+81[-\s]?\d{1,4}[-\s]\d{1,4}[-\s]\d{3,4})(?![\d.])',
 'postal':r'〒\s*\d{3}[-‐ー]?\d{4}',
 'account-or-address-field':r'(?:ご?住所|自宅|口座番号|社員番号|会員番号|マイナンバー|連絡先|本人氏名|勤務先|家族構成|連絡用メール|個人情報|社外秘|内部資料|社内限り)\s*[:：=]|(?:自宅住所|本人口座|パスワード)\s+\S{3,}',
 'secret':r'(?i)(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{22,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[A-Z0-9]{16})',
 'local-or-private-reference':r'(?i)(?:file://|sandbox:|sediment://|[a-z]:[\\/]users[\\/]|/home/[^/ ]+/|libfile[_-][a-z0-9]{10,}|Sentinel_[a-z0-9]{10,}|chatgpt\.com/(?:c|dots|library)(?:[/?#]|$))',
}
BLOCKED_TAGS={'script','iframe','object','embed','form','input','textarea','svg','link','base','audio','video','source','template'}
SAFE_FILE=re.compile(r'(?:index\.html|archive/index\.html|20\d\d/\d\d/\d\d/index\.html|\.nojekyll)')
def norm(s):
 return unicodedata.normalize('NFKC',html.unescape(unquote(s))).translate(dict.fromkeys(map(ord,'\u200b\u200c\u200d\u2060\ufeff')))
class Page(HTMLParser):
 def __init__(self): super().__init__(convert_charrefs=True);self.err=set();self.text=[]
 def handle_comment(self,s): self.err.add('HTML comment')
 def handle_starttag(self,tag,attrs):
  if tag in BLOCKED_TAGS: self.err.add('active or embedded content')
  for key,v in attrs:
   x=norm(v or '')
   if key in {'src','srcset','action','formaction','poster','ping','srcdoc','nonce'} or key.startswith('on'): self.err.add('unreviewed or active resource')
   if key=='http-equiv': self.err.add('HTTP equivalent metadata')
   if key=='href':
    if x.startswith('#') or x=='../../../archive/' or re.fullmatch(r'(?:\./(?:archive/|20\d\d/\d\d/\d\d/)|\.\./(?:20\d\d/\d\d/\d\d/)?)',x): pass
    else:
     try:
      u=urlsplit(x);host=u.hostname or ''
      if u.scheme!='https' or not host or u.username or u.password or host=='localhost' or host.endswith(('.local','.internal')) or re.fullmatch(r'[\d.]+|[0-9a-fA-F:]+',host): self.err.add('nonpublic or unsafe URL')
      if re.search(r'(?i)(?:^|&)(?:token|signature|sig|key|auth|password|session|email|user_id)=',u.query):self.err.add('sensitive URL parameter')
     except ValueError: self.err.add('invalid URL')
   self.text.append(x)
 def handle_data(self,s): self.text.append(norm(s))
def scan(source):
 ps=Page();ps.feed(source);ps.close()
 for text in (norm(source),' '.join(ps.text)):
  for name,pat in CHECKS.items():
   target=re.sub(r"(?<!\d)20\d{2}-\d{2}-\d{2}(?!\d)"," <date> ",text) if name=='jp-phone' else text
   if re.search(pat,target):ps.err.add(name)
  if re.search(r'(?i)url\s*\(|@import\b',text):ps.err.add('external CSS resource')
 return sorted(ps.err)
def main():
 a=argparse.ArgumentParser()
 a.add_argument('site',type=Path);a.add_argument('--reviews',type=Path,required=True)
 opts=a.parse_args(); files=list(opts.site.rglob('*'))
 if not files:sys.exit('BLOCK no payload')
 booked=json.loads(opts.reviews.read_text(encoding='utf-8'))
 passed=True
 for p in files:
  name=p.relative_to(opts.site).as_posix()
  if p.is_symlink(): reasons=['symlink']
  elif p.is_dir():continue
  elif not SAFE_FILE.fullmatch(name):reasons=['unexpected public file']
  elif name=='.nojekyll':
   reasons=[] if p.stat().st_size==0 else ['nonempty marker']
  else:
   raw=p.read_bytes(); reasons=scan(raw.decode('utf-8'))
   entry=booked.get(name,{})
   if entry.get('sha256')!=hashlib.sha256(raw).hexdigest() or entry.get('context_review')!='public-sources-only':reasons.append('missing or stale contextual review')
  if reasons:
   passed=False;print('BLOCK:',', '.join(reasons))
 if not passed:sys.exit(1)
 print('PASS: reviewed HTML only; no blocked indicators')
if __name__=='__main__':main()
