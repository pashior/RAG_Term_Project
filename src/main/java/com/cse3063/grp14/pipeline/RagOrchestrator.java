package com.cse3063.grp14.pipeline;

import com.cse3063.grp14.interfaces.*;
import com.cse3063.grp14.model.*;
import com.cse3063.grp14.tracing.*;

public class RagOrchestrator extends RagPipeline {

    private IntentDetector intentDetector;
    private QueryWriter queryWriter;
    private Retriever retriever;
    private Reranker reranker;
    private AnswerAgent answerAgent;
    private KeywordIndex keywordIndex;

    public RagOrchestrator(
            IntentDetector intentDetector,
            QueryWriter queryWriter,
            Retriever retriever,
            Reranker reranker,
            AnswerAgent answerAgent,
            KeywordIndex keywordIndex,
            TraceBus traceBus) {

        super(traceBus);

        this.intentDetector = intentDetector;
        this.queryWriter = queryWriter;
        this.retriever = retriever;
        this.reranker = reranker;
        this.answerAgent = answerAgent;
        this.keywordIndex = keywordIndex;
        this.traceBus = traceBus;
    }

    @Override
    protected void loadConfig(AppConfig Config) {
        this.config = Config;
    }

    @Override
    protected void detectIntent(Context ctx) {
        ctx.setIntent(intentDetector.detect(ctx.getOriginalQuestion()));
    }

    @Override
    protected void writeQuery(Context ctx) {
        ctx.setQueryTerms(queryWriter.write(ctx.getOriginalQuestion(), ctx.getIntent()));
    }

    @Override
    protected void retrieve(Context ctx) {
        ctx.setHits(retriever.retrieve(ctx.getQueryTerms(), keywordIndex));
    }

    @Override
    protected void rerank(Context ctx) {
        ctx.setHits(reranker.rerank(ctx.getQueryTerms(), ctx.getHits()));
    }

    @Override
    protected void generateAnswer(Context ctx) {
        ctx.setFinalAnswer(answerAgent.answer(ctx));
    }
}