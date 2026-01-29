package com.cse3063.grp14.app;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import java.util.Map;

import com.cse3063.grp14.strategy.*;
import com.cse3063.grp14.interfaces.*;
import com.cse3063.grp14.model.*;
import com.cse3063.grp14.pipeline.*;
import com.cse3063.grp14.tracing.*;

public class RagApp {

    public static void run(String configPath, String question) throws Exception {

        TraceBus traceBus = new TraceBus();

        Path logsDir = Paths.get("logs");

        try {
            Files.createDirectories(logsDir);
        } catch (java.io.IOException e) {
            throw new RuntimeException("Failed to create logs directory", e);
        }

        String path = logsDir.resolve("").toString();
        traceBus.subscribe(new JsonlTraceSink(path));

        ConfigLoader configLoader = new ConfigLoader();
        AppConfig config = configLoader.loadConfig(configPath);

        Chunker chunker = new Chunker();
        KeywordIndex keywordIndex;
        KeywordIndexer indexer = new KeywordIndexer();
        List<Chunk> chunks = null;

        try {
            chunks = chunker.createChunks(config.getDocPath(), "doc1", config.getChunkSize(), config.getChunkOverlap());
        } catch (IOException e) {
            e.printStackTrace();
        }

        Map<String, List<KeywordIndexEntry>> map = indexer.constructIndexMap(chunks);
        keywordIndex = new KeywordIndex();

        keywordIndex.setIndexMap((Map) map);

        String mjson = indexer.toJson(map);

        try {
            Path out = Paths.get("index.json");
            Files.write(out, mjson.getBytes());
        } catch (IOException e) {
            throw new RuntimeException("Failed to write mjson file", e);
        }

        IntentDetector intentDetector = new RuleIntentDetector(config);
        QueryWriter queryWriter = new HeuristicQueryWriter(config);
        Reranker reranker = new SimpleReranker();
        Retriever retriever = new KeywordRetriever();
        AnswerAgent answerAgent = new TemplateAnswerAgent();

        RagPipeline pipeline = new RagOrchestrator(intentDetector, queryWriter,
                retriever, reranker, answerAgent, keywordIndex, traceBus);

        pipeline.run(config, question);
    }
}
