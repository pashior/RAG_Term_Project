package com.cse3063.grp14.tracing;

import com.cse3063.grp14.interfaces.TraceObserver;

import java.util.ArrayList;
import java.util.List;

// [cite: 75] Observer-style
public class TraceBus {
    private final List<TraceObserver> observers = new ArrayList<>();

    public void subscribe(TraceObserver observer) {
        observers.add(observer);
    }

    // [cite: 140] TraceBus publishes Trace Events
    public void publish(TraceEvent event) {
        for (TraceObserver observer : observers) {
            observer.onEvent(event);
        }
    }
}