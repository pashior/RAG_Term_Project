package com.cse3063.grp14.tracing;

import com.cse3063.grp14.interfaces.TraceObserver;
import com.google.gson.Gson;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

public class JsonlTraceSink implements TraceObserver {

    private final String logFilePath;

    public JsonlTraceSink(String baseLogDir) {
        DateTimeFormatter dtf = DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss");
        String timestamp = LocalDateTime.now().format(dtf);
        this.logFilePath = baseLogDir + "/run-" + timestamp + ".jsonl";
    }

    @Override
    public void onEvent(TraceEvent event) {
        Gson gson = new Gson();
        String jsonLine = gson.toJson(event);

        try (PrintWriter writer = new PrintWriter(new FileWriter(logFilePath, true))) {
            writer.println(jsonLine);
        } catch (IOException e) {
            System.err.println("Error writing to JSONL trace file: " + e.getMessage());
        }
    }
}