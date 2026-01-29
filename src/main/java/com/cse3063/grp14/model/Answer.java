package com.cse3063.grp14.model;

public class Answer {

    private final String text;
    private final String citation;

    public Answer(String text, String citation) {
        this.text = text;
        this.citation = citation;
    }

    public String getText() {
        return text;
    }

    public String getCitation() {
        return citation;
    }

    @Override
    public String toString() {
        return text + " (" +  citation + ")";
    }
}
