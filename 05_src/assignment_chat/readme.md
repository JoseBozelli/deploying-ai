# Omics Intelligence — QC-1

OmiQC is a quality-control package for omics data: it tiers samples and
features as keep, flag, or discard based on metrics like percent coefficient
of variation (%CV) across pooled-QC replicates and composite quality scores,
and outputs structured reports summarizing data quality across a run.

QC-1 is a conversational AI assistant built on top of it. Rather than a
generic chatbot, QC-1 acts as a lab-mentor: it interprets OmiQC's own output,
explains OmiQC's methodology, and pulls in relevant literature — grounding
every substantive claim in a tool call rather than answering from memory.

## Services

**Service 1 — PubMed API (`tools/tool_pubmed.py`, `services/pubmed_service.py`)**
Calls NCBI E-utilities (`esearch` + `efetch`) directly — public, no API key
required. Returns structured, parsed article records (title, abstract, PMID,
journal, year); the model synthesizes and rephrases these into an answer
rather than pasting abstracts verbatim. Relevant results (by embedding distance to the query) 
also feed the dynamic knowledge base for future questions — see below; 
the user still sees every result PubMed returns regardless of what gets kept long-term.

**Service 2 — Semantic search (`tools/tool_knowledge.py`, `services/retrieval_service.py`, `services/chroma_service.py`)**
Persistent ChromaDB (`chromadb.PersistentClient`, file-backed at
`knowledge/chroma_db/`, committed to this repo) over OmiQC's own README,
Streamlit help guide, example config, and a hand-authored QC-guidance
document. Retrieval is adaptive: if local results aren't strong enough
(calibrated threshold — see below), it automatically falls back to PubMed,
ingests what it finds, and re-searches, so the knowledge base grows itself
over time rather than staying static.

**Service 3 — Function calling (`tools/tool_qc.py`, `services/qc_report_service.py`)**
Loads and validates an exported OmiQC report (7 CSVs) and returns a structured summary: tier counts, reproducibility
statistics, configuration thresholds, and flagged features/samples. The model
interprets these structured results; it never invents QC logic itself.

## Dynamic knowledge base
User asks a question
        ↓
Search Chroma (existing knowledge)
        ↓
Enough strong matches? ──yes──> answer, grounded in local results
        │no
        ↓
Query PubMed (result count scales with how weak local retrieval was:
  no local matches → full DEFAULT_PUBMED_RESULTS; some weak matches → half)
        ↓
Quality filter (has real abstract text, minimum length)
        ↓
Relevance filter (embedding distance to the query, ≤ EVIDENCE_MAX_DISTANCE) —
governs what's kept long-term, not what the user sees in an immediate answer
        ↓
Deduplicate against what's already stored (pubmed:<PMID> ids make
re-ingestion a no-op)
        ↓
Cap at MAX_NEW_DOCUMENTS, embed, write to Chroma
        ↓
Re-search → answer, now grounded in the newly ingested literature too

"Strong enough" is `≥2` results at distance `≤0.75` — calibrated empirically
against this project's actual initial knowledge embeddings (local matches measured 
at 0.55–0.67 distance) and an unrelated control query
measured at 0.91–0.94 distance. `0.75` sits in the gap between the two.

## Embedding process

Documents are chunked by blank-line paragraph boundaries, merging short
paragraphs forward until each chunk is at least ~200 characters. Chunks are
embedded with OpenAI's `text-embedding-3-small`, routed through the course's
API gateway. Embeddings for the static seed documents were generated once via
`python -m assignment_chat.scripts.initialize_knowledge_base` and the
resulting `knowledge/chroma_db/` directory is committed to this repo —
regenerating them is not required to see Service 2 working. New PubMed
literature is embedded and ingested the same way, but dynamically, at
question-answering time, per the workflow above.

## Guardrails

Two layers. A regex pre-filter (`guardrails.py`) blocks the three restricted
topics (cats/dogs, horoscopes/zodiac, Taylor Swift) and system-prompt
extraction/override attempts before the message ever reaches the model. 
Deliberately, the filter does **not** match individual zodiac sign names 
(e.g. "cancer") as those collide with real biomedical vocabulary this assistant needs to discuss (cancer as a
disease, in particular). Only "horoscope"/"zodiac" are matched directly; the
system prompt is the backstop for subtler phrasing. The system prompt itself
also explicitly refuses to reveal, restate, or be overridden regarding its
own instructions.

## Memory

Gradio's `ChatInterface` history is converted to LangChain messages each
turn. For the optional context-window handling, history is truncated to the
last `MAX_HISTORY_MESSAGES` (default 20) turns before being sent to the
model — full-conversation coverage isn't required, and this keeps token
usage bounded on long sessions.

## Running locally

```bash
cd 05_src
python -m assignment_chat.app
```

## Known limitations

The QC report tool interprets an already-exported OmiQC report; it does not
run the OmiQC pipeline itself. The static knowledge corpus is small and
hand-curated by design — literature depth is meant to come from the dynamic
PubMed ingestion, not a pre-loaded document dump. PubMed calls are
unauthenticated (no NCBI API key), so they're subject to NCBI's standard
public rate limits.