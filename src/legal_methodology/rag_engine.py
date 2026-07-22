"""Offline shared methodology RAG primitives. No network or rights decisions occur here."""
from __future__ import annotations
import hashlib, html.parser, math, re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
TOKEN=re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*|[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
CJK_RUN=re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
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
 lines=[]; blank=False
 for raw in text.splitlines():
  line=re.sub(r'\s+',' ',raw.strip())
  if not line:
   if lines and not blank:
    lines.append('')
   blank=True
   continue
  lines.append(line); blank=False
 while lines and lines[-1]=='': lines.pop()
 return Document(source_id,expert_id,url,title,document_type,'\n'.join(lines),datetime.now(timezone.utc).isoformat())
def _hash(text):return hashlib.sha256(text.encode()).hexdigest()
def _lexical_terms(text):
 terms=[]
 for token in TOKEN.findall(text):
  lower=token.lower()
  if CJK_RUN.fullmatch(token):
   chars=list(token)
   terms.extend(chars)
   terms.extend(token[i:i+2] for i in range(max(0,len(token)-1)))
  else:
   terms.append(lower)
 return terms
def _token_count(text): return len(_lexical_terms(text))
def _indexable_text(chunk):
 fields=[chunk.get('text',''),chunk.get('title',''),chunk.get('section_title',''),chunk.get('structure_axis',''),chunk.get('source_family','')]
 fields.extend(str(term) for term in chunk.get('retrieval_terms',[]) if term)
 return '\n'.join(field for field in fields if field)
def _paragraphs(text): return [p.strip() for p in re.split(r'\n\s*\n+',text) if p.strip()]
def _paragraphs_from_lines(lines,start=1):
 paragraphs=[]; current=[]; number=start
 for line in lines:
  if line.strip():
   current.append(line.strip())
  elif current:
   paragraphs.append((number,' '.join(current)))
   current=[]; number+=1
 if current: paragraphs.append((number,' '.join(current)))
 return paragraphs
def _is_heading(text):
 words=TOKEN.findall(text)
 if not words or len(words)>12: return False
 stripped=text.strip()
 if stripped.endswith(':'): return True
 if stripped.isupper() and len(stripped)>5: return True
 return False
def _semantic_sections(text):
 sections=[]; title='front_matter'; body=[]; paragraph_no=1; start=1
 for line in text.splitlines():
  stripped=line.strip()
  if stripped and _is_heading(stripped):
   paragraphs=_paragraphs_from_lines(body,start)
   if paragraphs:
    sections.append((title,paragraphs,start))
   title=stripped.rstrip(':'); body=[]; start=paragraph_no
  else:
   body.append(line)
   if not stripped: paragraph_no+=1
 paragraphs=_paragraphs_from_lines(body,start)
 if paragraphs: sections.append((title,paragraphs,start))
 return _merge_short_sections(sections) or [('body',[(1,text.strip())],1)]
def _merge_short_sections(sections,min_tokens=25):
 merged=[]; pending=list(sections)
 i=0
 while i<len(pending):
  title,paragraphs,start=pending[i]
  count=_token_count(' '.join(text for _,text in paragraphs))
  if count<min_tokens and i+1<len(pending):
   next_title,next_paragraphs,next_start=pending[i+1]
   pending[i+1]=(f'{title} / {next_title}',paragraphs+next_paragraphs,start)
  elif count<min_tokens and merged:
   prev_title,prev_paragraphs,prev_start=merged.pop()
   merged.append((f'{prev_title} / {title}',prev_paragraphs+paragraphs,prev_start))
  else:
   merged.append((title,paragraphs,start))
  i+=1
 return merged
def _sentences(text):
 parts=re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])',text.strip())
 return [part.strip() for part in parts if part.strip()]
def _split_long_text(text,max_tokens,overlap_sentences=1):
 sentences=_sentences(text)
 if len(sentences)<=1:
  words=TOKEN.findall(text); chunks=[]; step=max(1,max_tokens-40)
  for start in range(0,len(words),step):
   chunks.append(' '.join(words[start:start+max_tokens]))
  return [chunk for chunk in chunks if chunk]
 chunks=[]; current=[]
 for sentence in sentences:
  candidate=' '.join(current+[sentence])
  if current and _token_count(candidate)>max_tokens:
   chunks.append(' '.join(current))
   current=(current[-overlap_sentences:] if overlap_sentences else [])+[sentence]
  else:
   current.append(sentence)
 if current: chunks.append(' '.join(current))
 return chunks
def _chunk_section(paragraphs,target_tokens,max_tokens):
 chunks=[]; current=[]; current_start=None
 for paragraph_no,paragraph in paragraphs:
  count=_token_count(paragraph)
  if count>max_tokens:
   if current:
    chunks.append((current_start,'\n\n'.join(current),'semantic_paragraph_group'))
    current=[]; current_start=None
   for piece in _split_long_text(paragraph,max_tokens):
    chunks.append((paragraph_no,piece,'semantic_sentence_window'))
   continue
  candidate='\n\n'.join(current+[paragraph])
  if current and _token_count(candidate)>target_tokens:
   chunks.append((current_start,'\n\n'.join(current),'semantic_paragraph_group'))
   current=[paragraph]; current_start=paragraph_no
  else:
   if current_start is None: current_start=paragraph_no
   current.append(paragraph)
 if current:
  chunks.append((current_start,'\n\n'.join(current),'semantic_paragraph_group'))
 return chunks
def _merge_chunk_text(base,extra):
 base['text']=base['text']+'\n\n'+extra['text']
 base['token_count']=_token_count(base['text'])
 base['content_hash']=_hash(base['text'])
 extra_title=extra.get('section_title')
 if extra_title and extra_title not in base.get('section_title',''):
  base['section_title']=f"{base.get('section_title','body')} / {extra_title}"
  base['locator']['section_title']=base['section_title']
 base['chunk_type']='semantic_merged_short_unit'
def _repair_tiny_chunks(chunks,min_tokens=25):
 repaired=[]
 for chunk in chunks:
  if chunk['token_count']<min_tokens and repaired:
   _merge_chunk_text(repaired[-1],chunk)
  else:
   repaired.append(chunk)
 if len(repaired)>1 and repaired[0]['token_count']<min_tokens:
  first=repaired.pop(0)
  repaired[0]['text']=first['text']+'\n\n'+repaired[0]['text']
  repaired[0]['token_count']=_token_count(repaired[0]['text'])
  repaired[0]['content_hash']=_hash(repaired[0]['text'])
  repaired[0]['chunk_type']='semantic_merged_short_unit'
 for index,chunk in enumerate(repaired):
  chunk['previous_chunk_id']=repaired[index-1]['chunk_id'] if index else None
  chunk['next_chunk_id']=repaired[index+1]['chunk_id'] if index+1<len(repaired) else None
 return repaired
def structural_chunks(doc, size=300):
 target_tokens=max(120,size)
 max_tokens=max(target_tokens+120,int(target_tokens*1.5))
 out=[]; prev=None
 for section_no,(section_title,paragraphs,section_start) in enumerate(_semantic_sections(doc.text),1):
  section_chunks=_chunk_section(paragraphs,target_tokens,max_tokens)
  for chunk_no,(paragraph_no,text,chunk_type) in enumerate(section_chunks,1):
   cid=f'{doc.source_id}-s{section_no}-c{chunk_no}'
   tokens=_token_count(text)
   out.append({'chunk_id':cid,'parent_chunk_id':f'{doc.source_id}-s{section_no}','source_id':doc.source_id,'expert_id':doc.expert_id,'document_type':doc.document_type,'section_type':'semantic_section','section_title':section_title,'chunk_type':chunk_type,'title':doc.title,'text':text,'token_count':tokens,'language':'en','locator':{'canonical_url':doc.canonical_url,'section':str(section_no),'section_title':section_title,'paragraph':paragraph_no or section_start,'retrieved_at':doc.retrieved_at},'previous_chunk_id':prev,'next_chunk_id':None,'content_hash':_hash(text),'generated_at':doc.retrieved_at,'pipeline_version':'shared-rag-v2-semantic'})
   if prev:out[-2]['next_chunk_id']=cid
   prev=cid
 return _repair_tiny_chunks(out)
class HybridIndex:
 """BM25 plus deterministic character n-gram semantic proxy, explicitly local lexical-semantic baseline."""
 def __init__(self,chunks):
  self.chunks=chunks;self.df=Counter();self.tf=[];self.length=[]
  for c in chunks:
   t=Counter(_lexical_terms(_indexable_text(c)));self.tf.append(t);self.length.append(sum(t.values()));self.df.update(t.keys())
  self.avg=sum(self.length)/max(1,len(self.length));self.version='shared-rag-v1-bm25-chargram'
 def search(self,query,expert_id=None,k=5):
  q=Counter(_lexical_terms(query));n=len(self.chunks); ranked=[]
  for i,c in enumerate(self.chunks):
   if expert_id and c['expert_id']!=expert_id:continue
   bm=sum(math.log((n-self.df[t]+.5)/(self.df[t]+.5)+1)*(self.tf[i][t]*2.2)/(self.tf[i][t]+1.2*(.25+.75*self.length[i]/self.avg))*v for t,v in q.items())
   a=set(query.lower());b=set(c['text'].lower());vec=len(a&b)/max(1,len(a|b));ranked.append((bm+vec,bm,vec,c))
  ranked.sort(reverse=True,key=lambda x:x[0]);return [{'query':query,'expert_id':expert_id,'lexical_score':b,'vector_score':v,'fusion_score':f,'rerank_score':f,'rank':r+1,'chunk_id':c['chunk_id'],'parent_chunk_id':c['parent_chunk_id'],'source_id':c['source_id'],'locator':c['locator'],'section_title':c.get('section_title'),'chunk_type':c.get('chunk_type'),'retrieval_run_id':_hash(query)[:12],'index_version':self.version,'text':c['text']} for r,(f,b,v,c) in enumerate(ranked[:k]) if f>0]
