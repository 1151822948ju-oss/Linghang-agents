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
def test_semantic_chunking_preserves_method_boundaries():
 text='''Role in the Brandeis methodology agent:
This source identifies a public institution and the affected group.

Method axes:
institutional competence; social facts; evidence preference.

Boundary:
This is not current law and cannot answer the user by itself.'''
 d=parse_html('s2','brandeis','https://example.test/b',f'<pre>{text}</pre>')
 chunks=structural_chunks(d)
 titles={chunk['section_title'] for chunk in chunks}
 assert any('Role in the Brandeis methodology agent' in title for title in titles)
 assert any('Method axes' in title for title in titles)
 assert all(chunk['section_type']=='semantic_section' for chunk in chunks)
 assert all(chunk['chunk_type'] for chunk in chunks)
