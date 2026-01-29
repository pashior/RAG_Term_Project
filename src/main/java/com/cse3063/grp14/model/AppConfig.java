package com.cse3063.grp14.model;

import java.util.List;
import java.util.Map;

public class AppConfig {
    private String docPath;
    private String intentStrategy;
    private String queryStrategy;
    private String retrievalStrategy;
    private String rerankingStrategy;
    private String answerStrategy;
    private int chunkSize;
    private int chunkOverlap;

    private Map<String, List<String>> intentRules;
    private List<String> stopwords;
    private Map<String, Object> params;
    private List<String> intentPriority;

    public int getChunkOverlap() {
        return chunkOverlap;
    }

    public void setChunkOverlap(int chunkOverlap) {
        this.chunkOverlap = chunkOverlap;
    }

    public int getChunkSize() {
        return chunkSize;
    }

    public void setChunkSize(int chunkSize) {
        this.chunkSize = chunkSize;
    }

    public String getDocPath() {
        return docPath;
    }

    public void setDocPath(String docPath) {
        this.docPath = docPath;
    }

    public String getRerankingStrategy() {
        return rerankingStrategy;
    }

    public void setRerankingStrategy(String rerankingStrategy) {
        this.rerankingStrategy = rerankingStrategy;
    }

    public String getAnswerStrategy() {
        return answerStrategy;
    }

    public void setAnswerStrategy(String answerStrategy) {
        this.answerStrategy = answerStrategy;
    }

    public String getRetrievalStrategy() {
        return retrievalStrategy;
    }

    public void setRetrievalStrategy(String retrievalStrategy) {
        this.retrievalStrategy = retrievalStrategy;
    }

    public String getIntentStrategy() {
        return intentStrategy;
    }

    public void setIntentStrategy(String intentStrategy) {
        this.intentStrategy = intentStrategy;
    }

    public String getQueryStrategy() {
        return queryStrategy;
    }

    public void setQueryStrategy(String queryStrategy) {
        this.queryStrategy = queryStrategy;
    }

    public Map<String, List<String>> getIntentRules() {
        return intentRules;
    }

    public void setIntentRules(Map<String, List<String>> intentRules) {
        this.intentRules = intentRules;
    }

    public List<String> getStopwords() {
        return stopwords;
    }

    public void setStopwords(List<String> stopwords) {
        this.stopwords = stopwords;
    }

    public Map<String, Object> getParams() {
        return params;
    }

    public void setParams(Map<String, Object> params) {
        this.params = params;
    }

    public List<String> getIntentPriority() {
        return intentPriority;
    }

    public void setIntentPriority(List<String> intentPriority) {
        this.intentPriority = intentPriority;
    }
}