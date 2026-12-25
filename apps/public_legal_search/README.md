# Public LegalRAG Library

Next.js and TypeScript app for browsing books, searching Khmer legal text, and
reading individual articles. The Node.js server loads a saved BM25 index.

## Run the full library locally

Use the project's Python environment and Node.js 22.18 or later. Open
[Build both LegalRAG BM25 indexes](../../data-pipeline/bm25/build_bm25_index.ipynb)
and run all cells. Then start the app from the repository root:

```sh
cd apps/public_legal_search
npm ci
npm run dev
```

Open [127.0.0.1:3000](http://127.0.0.1:3000). The notebook rebuilds the Python
RAG index at `data/bm25/` and the web library's `articles.jsonl` and
`bm25-index.json` under `server/data/local/` in the app directory. Re-run the
notebook after changing the source data and restart the services so they load
the new files. Full corpus mode is restricted to local development.

## Ask the legal library

The `/chat` page uses DeepSeek to expand each question into a few legal search
queries, runs those queries against the local BM25 index, then streams an answer
grounded in the retrieved articles. Set `SANDBASE_API_KEY` in the app's server
environment. `SANDBASE_BASE_URL` defaults to `https://api.sandbase.ai/v1`, and
`SANDBASE_MODEL` defaults to `deepseek/deepseek-v4.1-flash:free`. Keep the API
key server-side; it is never sent to the browser. Set
`SANDBASE_QUERY_EXPANSION=false` to send the original question directly to BM25,
or `true` to let DeepSeek expand it with Cambodian legal terminology.
`SANDBASE_TIMEOUT_MS` controls the timeout for each Sandbase request and defaults
to 90,000 milliseconds.

For the fictional Khmer preview, run `LEGALRAG_PUBLIC_CORPUS=sample npm run dev`.
Try `កិច្ចសន្យា`, `មាត្រា ២`, or `sample-civil-1`. Production builds default to
the bundled sample. To rebuild its index, run
`python3 data-pipeline/bm25/build_public_index.py sample` from the repository root.

## Build an index for approved articles

Review the article text and linked sources you want to publish. Make a local text
file with one approved `article_id` per line. From the repository root:

```sh
python3 data-pipeline/bm25/build_public_index.py approved --approved-ids /path/to/approved-ids.txt
cd apps/public_legal_search
LEGALRAG_PUBLIC_CORPUS=approved npm run dev
```

The command writes approved Khmer articles, grouped by book, and their weighted
BM25 index into `server/data/approved/`. Both files are Git-ignored. The index
stores article IDs and a manifest used to verify the JSONL, article order,
stopwords, and analyzer version.

The Python exporter computes Lucene-style BM25 weights (`k1=1.5`, `b=0.75`).
It calls the same Khmer tokenizer that TypeScript uses for live queries, via
Node.js, to keep document and query tokens compatible. The Python RAG system
uses BM25S with the Khmer-NLTK tokenizer.

Book and search pages render bounded article summaries. The reader serves one
full article. Visitors can collect any article shown by this public service.

## Hosting

For a non-commercial deployment, use a Vercel Hobby project scoped to this app
directory. Set `LEGALRAG_PUBLIC_CORPUS=approved` and the build command to
`npm run build`. With the Vercel CLI, upload the reviewed JSONL export and its
matching BM25 index from the app directory. A Git deployment cannot obtain the
ignored local files. Check the deployment file list and resulting function size
before launch. [Deployment upload rules](https://vercel.com/docs/deployments/vercel-ignore)
