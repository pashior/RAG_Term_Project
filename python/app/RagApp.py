from __future__ import annotations

from factory.ComponentFactory import ComponentFactory
from model.AppConfig import AppConfig
from model.Context import Context
from services.IngestionService import IngestionService


class RagApp:
    @staticmethod
    def ingest(config: AppConfig) -> tuple[str, str]:
        factory = ComponentFactory(config)
        ingestion: IngestionService = factory.create_ingestion_service()
        result = ingestion.ingest(config)
        return ingestion.save_artifacts(config, result)

    @staticmethod
    def ask(config: AppConfig, question: str) -> str:
        factory = ComponentFactory(config)
        ingestion: IngestionService = factory.create_ingestion_service()
        index = ingestion.load_index(config)

        retriever = factory.create_retriever()
        reranker = factory.create_reranker()
        answer_agent = factory.create_answer_agent()

        ctx = Context(original_question=question)
        hits = retriever.retrieve(question, index)
        hits = reranker.rerank(question, hits)
        ctx.hits = hits
        answer = answer_agent.answer(ctx)

        ctx.final_answer = answer
        return answer
