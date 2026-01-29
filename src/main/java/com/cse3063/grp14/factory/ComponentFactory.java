package com.cse3063.grp14.factory;

import com.cse3063.grp14.strategy.*;
import com.cse3063.grp14.interfaces.*;
import com.cse3063.grp14.model.*;

public class ComponentFactory {

    private AppConfig config;

    public ComponentFactory(AppConfig config) {
        this.config = config;
    }

    public IntentDetector createIntentDetector() {

        String strategy = config.getIntentStrategy();

        if ("rule".equalsIgnoreCase(strategy)) {
            return new RuleIntentDetector(config);
        }
        throw new IllegalArgumentException("Unknown IntentDetector strategy: " + strategy);
    }

    public QueryWriter createQueryWriter() {
        String strategy = config.getQueryStrategy();

        if ("heuristic".equalsIgnoreCase(strategy)) {
            return new HeuristicQueryWriter(config);
        }
        throw new IllegalArgumentException("Unknown QueryWriter strategy: " + strategy);
    }

    public Retriever createRetriever() {
        String strategy = config.getRetrievalStrategy();

        if ("keyword".equalsIgnoreCase(strategy)) {
            return new KeywordRetriever();
        }
        throw new IllegalArgumentException("Unknown Retriever strategy: " + strategy);
    }

    public Reranker createReranker() {
        String strategy = config.getRerankingStrategy();

        if ("simple".equalsIgnoreCase(strategy)) {
            return new SimpleReranker();
        } else if ("noop".equalsIgnoreCase(strategy)) {
            return new NoOpReranker();
        }
        throw new IllegalArgumentException("Unknown Reranker strategy: " + strategy);
    }

    public AnswerAgent createAnswerAgent() {
        String strategy = config.getAnswerStrategy();

        if ("template".equalsIgnoreCase(strategy)) {
            return new TemplateAnswerAgent();
        }
        throw new IllegalArgumentException("Unknown AnswerAgent strategy: " + strategy);
    }
}