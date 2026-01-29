package com.cse3063.grp14.pipeline;

import com.cse3063.grp14.model.*;
import com.cse3063.grp14.tracing.*;

public abstract class RagPipeline {

    protected TraceBus traceBus;
    protected AppConfig config;

    public RagPipeline(TraceBus traceBus) {
        this.traceBus = traceBus;
    }

    public final void run(AppConfig config, String question) {
        long startTime;
        Context context = new Context(question);

        /*
         * startTime = System.currentTimeMillis();
         * try {
         * loadConfig(configPath);
         * publishTrace("ConfigLoading", configPath, "Config Loaded", startTime);
         * } catch (Exception e) {
         * publishTrace("Error", "loadConfig", e.getMessage(), startTime);
         * e.printStackTrace();
         * return;
         * }
         */

        startTime = System.currentTimeMillis();
        try {
            detectIntent(context);
            publishTrace("IntentDetection", context.getOriginalQuestion(), context.getIntent(), startTime);
        } catch (Exception e) {
            publishTrace("Error", "detectIntent", e.getMessage(), startTime);
            e.printStackTrace();
            return;
        }

        startTime = System.currentTimeMillis();
        try {
            writeQuery(context);
            publishTrace("QueryWriting", context.getIntent(), context.getQueryTerms(), startTime);
        } catch (Exception e) {
            publishTrace("Error", "writeQuery", e.getMessage(), startTime);
            e.printStackTrace();
            return;
        }

        startTime = System.currentTimeMillis();
        try {
            retrieve(context);
            publishTrace("Retrieval", context.getQueryTerms(),
                    (context.getHits() == null ? 0 : context.getHits().size()) + " hits", startTime);

        } catch (Exception e) {
            publishTrace("Error", "retrieve", e.getMessage(), startTime);
            e.printStackTrace();
            return;
        }

        startTime = System.currentTimeMillis();
        try {
            rerank(context);
            publishTrace("Reranking", "Raw Hits", "Top-K Sorted Hits", startTime);
        } catch (Exception e) {
            publishTrace("Error", "rerank", e.getMessage(), startTime);
            e.printStackTrace();
        }

        startTime = System.currentTimeMillis();
        try {
            generateAnswer(context);
            publishTrace("AnswerGeneration", context.getHits(), context.getFinalAnswer(), startTime);

            System.out.println(context.getFinalAnswer());

        } catch (Exception e) {
            traceBus.publish(new TraceEvent("Error", "generateAnswer", e.getMessage(), System.currentTimeMillis()));
            e.printStackTrace();
        }
    }

    private void publishTrace(String stage, Object input, Object output, long startTime) {
        long duration = System.currentTimeMillis() - startTime;
        TraceEvent event = new TraceEvent(stage, input, output, duration);
        traceBus.publish(event);
    }

    protected abstract void loadConfig(AppConfig config);

    protected abstract void detectIntent(Context ctx);

    protected abstract void writeQuery(Context ctx);

    protected abstract void retrieve(Context ctx);

    protected abstract void rerank(Context ctx);

    protected abstract void generateAnswer(Context ctx);
}