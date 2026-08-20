from typing import Any, Dict, Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field

from tiny_rag import init_rag, prompt_rag

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rag")

app = FastAPI(title="Simple RAG API", version="0.1.0")

logger.info("Initializing the RAG... ")
query_engine = init_rag()
logger.info("done.\n\n")


class Filters(BaseModel):
    product: Optional[str] = None
    language: Optional[str] = None


class RAGQueryRequest(BaseModel):
    use_case: str = Field(..., examples=["support_kb"])
    question: str = Field(..., examples=["Miten lisenssin uusinta tehdään?"])
    filters: Optional[Filters] = None


class SourceItem(BaseModel):
    doc_id: str
    title: str
    chunk_id: str
    score: float


class RAGQueryResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    grounded: bool
    use_case: str


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/rag/query", response_model=RAGQueryResponse)
def rag_query(payload: RAGQueryRequest) -> RAGQueryResponse:

    global query_engine

    # Tämä on vielä vain yksinkertainen placeholder-vastaus.
    # Tähän kohtaan tulee myöhemmin:
    # 1) käyttöoikeuksien tarkistus
    # 2) retrieval / vektorihaku
    # 3) LLM-kutsu
    # 4) lähteiden palautus

    product = payload.filters.product if payload.filters else "tuntematon tuote"
    language = payload.filters.language if payload.filters else "tuntematon kieli"

    #answer = (
    #    f"Demo-vastaus käyttötapaukselle '{payload.use_case}'. "
    #    f"Kysymys oli: '{payload.question}'. "
    #    f"Filtterit: product={product}, language={language}. "
    #    f"Tähän kohtaan liitetään varsinainen RAG-haku ja mallikutsu."
    #)
    logger.info(f"Prompt: {payload.question}\n")
    answer_obj = prompt_rag( query_engine, payload.question )
    answer = answer_obj.response
    logger.info(f"Answer: {answer}\n\n")

    sources = [
        SourceItem(
            doc_id="kb-001",
            title="XSuite License Guide",
            chunk_id="kb-001#3",
            score=0.92,
        )
    ]

    return RAGQueryResponse(
        answer=answer,
        sources=sources,
        grounded=True,
        use_case=payload.use_case,
    )