package com.cse3063.grp14.model;

public class KeywordIndexEntry {

    private String docId;
    private int chunkId;
    private double tf;
    private String text;

    public KeywordIndexEntry(String docId, int chunkId, double tf) {
        this.docId = docId;
        this.chunkId = chunkId;
        this.tf = tf;
    }

    // Getter and Setter methods
    public String getDocId() {
        return docId;
    }

    public void setDocId(String docId) {
        this.docId = docId;
    }

    public int getChunkId() {
        return chunkId;
    }

    public void setChunkId(int chunkId) {
        this.chunkId = chunkId;
    }

    public double getTf() {
        return tf;
    }

    public void setTf(double tf) {
        this.tf = tf;
    }

    public String getText() {
        return text;
    }

    public void setText(String text) {
        this.text = text;
    }
}
