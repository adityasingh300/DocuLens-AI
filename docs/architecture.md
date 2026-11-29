# Architecture notes

## Document lifetime

A Streamlit session owns one Workspace. Upload validation checks the extension, header and payload size. PyPDF reads the PDF structure and encryption flag before PyPDFLoader opens a temporary file. The loader emits one document per text-bearing page, including the original physical page number. Whitespace normalization retains paragraph breaks. A SHA-256 digest identifies the active bytes.

The workspace prepares the replacement before dropping the previous collection and history. Invalid files leave the prior workspace usable. A successful replacement resets citations, preview position and conversation. Reopening identical bytes reuses the active extraction and index. Failed index construction closes the candidate collection and leaves the new local document available for retry.

## Indexing and retrieval

RecursiveCharacterTextSplitter operates independently on each page using a 1,000-character maximum, a 200-character overlap target and paragraph, newline, word and character separators. Natural split points and page boundaries can shorten the overlap. Each chunk carries the document fingerprint, sanitized filename, one-based page, chunk ID and character count.

The application batches up to 64 chunks per vector-store write. The official OpenAI embedding client embeds them and the Chroma integration stores them in an ephemeral collection with a random UUID. The embedding and chat clients have bounded retries and timeouts. No application-level global cache holds document bytes, answers or vectors.

Search requests the smaller of three and the number of indexed chunks. Chroma uses cosine distance. A lower value means closer vectors. Results are displayed in retrieval order with their original text. Collection deletion is explicit on replacement and removal, with a finalizer for an expired workspace.

## Generation and citations

Follow-up resolution sees the last three question/answer pairs. The resulting standalone query and retrieved document excerpts are passed as distinct inputs. The factual-answer call has no conversation history or external tools. The guard requests a quote from a retrieved source and the server checks the ID and normalized quote. This avoids a numeric threshold that would require corpus-specific calibration.

The answer model produces Markdown blocks with structured source IDs and supporting quotes. Each displayed block passes source-membership and quote checks. Invalid citations fail closed with a retry message. The server renders page labels and exposes the retrieved passages. Structured checks cannot establish that every paraphrase logically follows from its quote. The guard also relies on the model's relevance judgment.

## Whole-document analysis

An explicit analysis action maps groups of six chunks to validated notes. For long results, groups of up to twelve notes are reduced to a selection of at most four. Each round reduces the size of a long list until at most eight notes remain. The reducer selects existing notes by index, which preserves original evidence and page mappings. No cross-document cache is involved.

## Integration references

- [PyPDFLoader](https://reference.langchain.com/python/langchain-community/document_loaders/pdf/PyPDFLoader)
- [OpenAIEmbeddings](https://reference.langchain.com/python/langchain-openai/embeddings/base/OpenAIEmbeddings)
- [ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai)
- [Chroma vector store](https://docs.langchain.com/oss/python/integrations/vectorstores/chroma)
- [GPT-4o mini](https://developers.openai.com/api/docs/models/gpt-4o-mini)
