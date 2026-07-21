"""Offline shared methodology RAG primitives. No network or rights decisions occur here."""
from __future__ import annotations
import hashlib, html.parser, math, re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
TOKEN=re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
@dataclass(frozen=True)
class Document:
 source_id:str; expert_id:str; canonical_url:str; title:str; document_type:str; text:str; retrieved_at:str
class _Text(html.parser.HTMLParser):
 def __init__(self): super().__init__(); self.parts=[]; self.skip=0
 def handle_starttag(self,t,a): self.skip+=t in {'nav','footer','script','style','aside'}
 def handle_endtag(self,t): self.skip-=t in {'nav','footer','script','style','aside'}
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def parse_html(source_id,expert_id,url,html,title=''):
 p=_Text();p.feed(html); text='\n'.join(x.strip() for x in p.parts if x.strip());return Document(source_id,expert_id,url,title,'html',text,datetime.now(timezone.utc).isoformat())
def parse_text(source_id,expert_id,url,text,title='',document_type='text'):
 return Document(source_id,expert_id,url,title,document_type,'\n'.join(x.strip() for x in text.splitlines() if x.strip()),datetime.now(timezone.utc).isoformat())
def _hash(text):return hashlib.sha256(text.encode()).hexdigest()
def structural_chunks(doc, size=300):
 parts=[p.strip() for p in re.split(r'\n\s*\n|(?=^[A-Z][A-Z ]{5,}$)',doc.text,flags=re.M) if p.strip()]; out=[]; prev=None
 for section_no,part in enumerate(parts,1):
  words=TOKEN.findall(part)
  for start in range(0,len(words),size):
   text=' '.join(words[start:start+size]); cid=f'{doc.source_id}-s{section_no}-c{start//size+1}'
   out.append({'chunk_id':cid,'parent_chunk_id':f'{doc.source_id}-s{section_no}','source_id':doc.source_id,'expert_id':doc.expert_id,'document_type':doc.document_type,'section_type':'section','title':doc.title,'text':text,'token_count':len(words[start:start+size]),'language':'en','locator':{'canonical_url':doc.canonical_url,'section':str(section_no),'paragraph':section_no,'retrieved_at':doc.retrieved_at},'previous_chunk_id':prev,'next_chunk_id':None,'content_hash':_hash(text),'generated_at':doc.retrieved_at,'pipeline_version':'shared-rag-v1'})
   if prev:out[-2]['next_chunk_id']=cid
   prev=cid
 return out
class HybridIndex:
 """BM25 plus deterministic character n-gram semantic proxy, explicitly local lexical-semantic baseline."""
 def __init__(self,chunks):
  self.chunks=chunks;self.df=Counter();self.tf=[];self.length=[]
  for c in chunks:
   t=Counter(w.lower() for w in TOKEN.findall(c['text']));self.tf.append(t);self.length.append(sum(t.values()));self.df.update(t)
  self.avg=sum(self.length)/max(1,len(self.length));self.version='shared-rag-v1-bm25-chargram'
 def search(self,query,expert_id=None,k=5):
  q=Counter(w.lower() for w in TOKEN.findall(query));n=len(self.chunks); ranked=[]
  for i,c in enumerate(self.chunks):
   if expert_id and c['expert_id']!=expert_id:continue
   bm=sum(math.log((n-self.df[t]+.5)/(self.df[t]+.5)+1)*(self.tf[i][t]*2.2)/(self.tf[i][t]+1.2*(.25+.75*self.length[i]/self.avg))*v for t,v in q.items())
   a=set(query.lower());b=set(c['text'].lower());vec=len(a&b)/max(1,len(a|b));ranked.append((bm+vec,bm,vec,c))
  ranked.sort(reverse=True,key=lambda x:x[0]);return [{'query':query,'expert_id':expert_id,'lexical_score':b,'vector_score':v,'fusion_score':f,'rerank_score':f,'rank':r+1,'chunk_id':c['chunk_id'],'parent_chunk_id':c['parent_chunk_id'],'source_id':c['source_id'],'locator':c['locator'],'retrieval_run_id':_hash(query)[:12],'index_version':self.version,'text':c['text']} for r,(f,b,v,c) in enumerate(ranked[:k]) if f>0]
