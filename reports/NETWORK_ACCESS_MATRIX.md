# Network access matrix — Task 2

Probed on 2026-07-21 with `curl -I -L --max-time 15`; no content was requested or saved.

| Domain | Category | Result | Classification |
|---|---|---|---|
| github.com | repository remote | CONNECT tunnel response 403 | environment proxy denied |
| www.loc.gov | Library of Congress | CONNECT tunnel response 403 | environment proxy denied |
| supreme.justia.com | public case-law publisher | CONNECT tunnel response 403 | environment proxy denied |
| www.govinfo.gov | US Government Publishing Office | CONNECT tunnel response 403 | environment proxy denied |
| archive.org | public archive | CONNECT tunnel response 403 | environment proxy denied |
| www.law.cornell.edu | university legal institute | CONNECT tunnel response 403 | environment proxy denied |
| www.brandeis.edu | university archive | CONNECT tunnel response 403 | environment proxy denied |

A zero HTTP response is an environment egress failure, not a rights-policy classification. No source is marked temporarily inaccessible solely from this report; the manifest remains unchanged until a permitted probe can record a source-specific HTTP result.
