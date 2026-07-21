import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from src.legal_methodology.rag_engine import parse_html,structural_chunks,HybridIndex
def test_html_chunk_and_hybrid_retrieval():
 d=parse_html('s1','brandeis','https://example.test/a','<nav>menu</nav><h1>Evidence</h1><p>Employment data supports a factual premise.</p>')
 chunks=structural_chunks(d); assert chunks and 'menu' not in chunks[0]['text']
 r=HybridIndex(chunks).search('employment evidence',expert_id='brandeis');assert r and r[0]['locator']['canonical_url']=='https://example.test/a' and r[0]['lexical_score']>0 and r[0]['vector_score']>0
def test_expert_filter():
 d=parse_html('s1','brandeis','https://example.test/a','<p>evidence premise</p>');assert not HybridIndex(structural_chunks(d)).search('evidence',expert_id='born')
