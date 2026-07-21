# Task 2 real public-corpus run

A Range GET and full GET succeeded for seven Library of Congress public U.S. Reports PDFs and one Internet Archive public-domain Brandeis book. PDFs were parsed with `pypdf 6.9.2`; the public-domain book was downloaded as text. This run produced 8 normalized documents and 373 structural chunks. Raw downloads are gitignored; `brandeis.downloads.json` stores URL, time, SHA-256, bytes, MIME, access class, and downloader version.

BM25 is built and retrieval examples are recorded in `brandeis-retrieval-examples.json`. A single low-confidence automated provisional rule cites a locatable chunk from the Brandeis public-domain book. No semantic embedding model/vector index has been built, so the Skill remains non-runnable and production flags remain false.
