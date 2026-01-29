package com.cse3063.grp14.tracing;

public class TraceEvent {
    public String stage;
    public Object input;
    public Object output;
    public long timestamp;

    public TraceEvent(String stage, Object input, Object output, long timestamp) {
        this.stage = stage;
        this.input = input;
        this.output = output;
        this.timestamp = timestamp;
    }
}
