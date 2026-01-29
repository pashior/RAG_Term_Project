package com.cse3063.grp14.model;

public class Chunk {

    private String docId;
    private int chunkId;
    private String text;
    private int startOffset;
    private int endOffset;

    public Chunk(String docId, int chunkId, String text, int startOffset, int endOffset) {
        this.docId = docId;
        this.chunkId = chunkId;
        this.text = text;
        this.startOffset = startOffset;
        this.endOffset = endOffset;
    }

    // Getter and setter methods
    public String getDocId() {
        return docId;
    }

    public int getChunkId() {
        return chunkId;
    }

    public String getText() {
        return text;
    }

    public int getStartOffset() {
        return startOffset;
    }

    public int getEndOffset() {
        return endOffset;
    }

    public void setDocId(String docId) {
        this.docId = docId;
    }

    public void setChunkId(int chunkId) {
        this.chunkId = chunkId;
    }

    public void setText(String text) {
        this.text = text;
    }

    public void setStartOffset(int startOffset) {
        this.startOffset = startOffset;
    }

    public void setEndOffset(int endOffset) {
        this.endOffset = endOffset;
    }

    // Simple JSON representation of the chunk
    public String toJson() {
        return String.format(
                "    { \"docId\": \"%s\", \"chunkId\": %d, \"startOffset\": %d, \"endOffset\": %d, \"text\": \"%s\" }",
                docId, chunkId, startOffset, endOffset,
                text.replace("\"", "\\\"").replace("\n", " ") // Simple escape
        );
    }
}
