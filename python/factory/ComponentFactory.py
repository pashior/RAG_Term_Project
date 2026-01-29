from __future__ import annotations

from model.AppConfig import AppConfig

from interfaces.AnswerAgent import AnswerAgent
from interfaces.ChunkEnricher import ChunkEnricher
from interfaces.EmbeddingClient import EmbeddingClient
from interfaces.IndexBuilder import IndexBuilder
from interfaces.IndexSerializer import IndexSerializer
from interfaces.LLMClient import LLMClient
from interfaces.Reranker import Reranker
from interfaces.Retriever import Retriever
from model.Chunker import Chunker
from services.IngestionService import IngestionService
from services.JsonVectorIndexSerializer import JsonVectorIndexSerializer
from strategy.EmbeddingIndexBuilder import EmbeddingIndexBuilder
from strategy.EmbeddingRetriever import EmbeddingRetriever
from strategy.HeuristicChunkEnricher import HeuristicChunkEnricher
from strategy.LLMAnswerAgent import LLMAnswerAgent
from strategy.LLMChunkEnricher import LLMChunkEnricher
from strategy.LLMReranker import LLMReranker
from strategy.NoOpChunkEnricher import NoOpChunkEnricher
from strategy.NoOpReranker import NoOpReranker
from strategy.SimpleReranker import SimpleReranker


class ComponentFactory:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    # ---------- LLM ----------
    def create_llm_client(self) -> LLMClient:
        params = self.config.params or {}
        provider = (params.get("llmProvider") or "openai").lower().strip()

        if provider == "gemini":
            from infra.GeminiLLMClient import GeminiLLMClient

            model = str(params.get("geminiModel") or "gemini-1.5-flash")
            api_key = params.get("geminiApiKey")
            return GeminiLLMClient(api_key=api_key, model=model)

        if provider == "openai":
            from infra.OpenAIResponsesLLMClient import OpenAIResponsesLLMClient

            model = str(params.get("openaiModel") or "gpt-4.1-mini")
            api_key = params.get("openaiApiKey")
            return OpenAIResponsesLLMClient(api_key=api_key, model=model)

        if provider == "groq":
            from infra.GroqChatCompletionsLLMClient import GroqChatCompletionsLLMClient

            model = str(params.get("groqModel") or "llama-3.1-70b-versatile")
            api_key = params.get("groqApiKey")
            return GroqChatCompletionsLLMClient(api_key=api_key, model=model)

        if provider == "stub":
            from infra.StubLLMClient import StubLLMClient

            return StubLLMClient()

        raise RuntimeError(f"Unknown llmProvider: {provider}")

    # ---------- Embeddings ----------
    def create_embedding_client(self) -> EmbeddingClient:
        params = self.config.params or {}
        provider = (params.get("embeddingProvider") or "openai").lower().strip()

        if provider == "gemini":
            from infra.GeminiEmbeddingClient import GeminiEmbeddingClient

            model = str(params.get("embeddingModel") or "text-embedding-004")
            api_key = params.get("geminiApiKey")
            return GeminiEmbeddingClient(api_key=api_key, model=model)

        if provider == "openai":
            from infra.OpenAIEmbeddingClient import OpenAIEmbeddingClient

            model = str(params.get("embeddingModel") or "text-embedding-3-small")
            api_key = params.get("openaiApiKey")
            return OpenAIEmbeddingClient(api_key=api_key, model=model)

        if provider == "stub":
            from infra.StubEmbeddingClient import StubEmbeddingClient

            dim = int(params.get("stubEmbeddingDim") or 64)
            return StubEmbeddingClient(dim=dim)

        raise RuntimeError(f"Unknown embeddingProvider: {provider}")

    # ---------- Enrichment ----------
    def create_chunk_enricher(self) -> ChunkEnricher:
        strat = (self.config.enrichmentStrategy or "heuristic").lower().strip()
        params = self.config.params or {}

        if strat == "noop":
            return NoOpChunkEnricher()

        if strat == "heuristic":
            # HeuristicChunkEnricher reads keywordTopN/summarySentences from config.params.
            return HeuristicChunkEnricher(self.config)

        if strat == "llm":
            llm = self.create_llm_client()
            fallback = HeuristicChunkEnricher(self.config)
            return LLMChunkEnricher(
                llm,
                heuristic_fallback=fallback,
                keyword_top_n=int(params.get("keywordTopN") or 10),
                summary_max_sentences=int(params.get("summarySentences") or 2),
                temperature=float(params.get("enrichTemperature") or 0.2),
                max_tokens=int(params.get("enrichMaxTokens") or 256),
            )

        raise RuntimeError(f"Unknown enrichmentStrategy: {strat}")

    # ---------- Indexing ----------
    def create_index_builder(self) -> IndexBuilder:
        emb = self.create_embedding_client()
        params = self.config.params or {}
        provider = str(params.get("embeddingProvider") or "openai")
        model = str(params.get("embeddingModel") or "text-embedding-3-small")
        batch = int(params.get("embeddingBatchSize") or 64)
        return EmbeddingIndexBuilder(
            emb,
            embedding_provider=provider,
            embedding_model=model,
            batch_size=batch,
        )

    def create_index_serializer(self) -> IndexSerializer:
        return JsonVectorIndexSerializer()

    def create_ingestion_service(self) -> IngestionService:
        return IngestionService(
            chunker=Chunker(),
            enricher=self.create_chunk_enricher(),
            index_builder=self.create_index_builder(),
            index_serializer=self.create_index_serializer(),
        )

    # ---------- Retrieval ----------
    def create_retriever(self) -> Retriever:
        params = self.config.params or {}
        top_k = int(params.get("topK") or 20)
        return EmbeddingRetriever(self.create_embedding_client(), top_k=top_k)

    # ---------- Rerank ----------
    def create_reranker(self) -> Reranker:
        params = self.config.params or {}
        strat = (params.get("rerankingStrategy") or self.config.rerankingStrategy or "noop").lower().strip()

        if strat == "noop":
            return NoOpReranker()

        if strat == "simple":
            return SimpleReranker()

        if strat == "llm":
            llm = self.create_llm_client()
            k = int(params.get("rerankTopK") or 5)
            return LLMReranker(llm, max_candidates=k)

        raise RuntimeError(f"Unknown rerankingStrategy: {strat}")

    # ---------- Answer ----------
    def create_answer_agent(self) -> AnswerAgent:
        params = self.config.params or {}
        top_ctx = int(params.get("answerTopKContext") or 1)
        return LLMAnswerAgent(self.create_llm_client(), top_k_ctx=top_ctx)
