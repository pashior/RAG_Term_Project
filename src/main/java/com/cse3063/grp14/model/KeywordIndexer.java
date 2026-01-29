package com.cse3063.grp14.model;

import java.util.*;

public class KeywordIndexer {
    public Map<String, List<KeywordIndexEntry>> constructIndexMap(List<Chunk> chunks) {
        Map<String, List<KeywordIndexEntry>> indexMap = new TreeMap<>();
        for (Chunk chunk : chunks) {// for each chunk
            String text = chunk.getText();
            String[] words = text.split("\\s+");// split by whitespace
            Map<String, Integer> freqMap = new HashMap<>();
            for (String word : words) {
                freqMap.put(word, freqMap.getOrDefault(word, 0) + 1);// count frequency in chunk
            }
            int totalWords = words.length;
            for (Map.Entry<String, Integer> entry : freqMap.entrySet()) {// for each unique word
                String keyword = entry.getKey();
                int freq = entry.getValue();
                double tf = (double) freq / totalWords;
                KeywordIndexEntry kie = new KeywordIndexEntry(chunk.getDocId(), chunk.getChunkId(), tf);
                kie.setText(chunk.getText());
                indexMap.computeIfAbsent(keyword, k -> new ArrayList<>()).add(kie);
            }
        }
        return indexMap;
    }

    // to JSON format
    public String toJson(Map<String, List<KeywordIndexEntry>> indexMap) {
        StringBuilder sb = new StringBuilder();
        sb.append("{\n");
        int keyCount = 0;

        for (Map.Entry<String, List<KeywordIndexEntry>> entry : indexMap.entrySet()) {
            sb.append("  \"").append(entry.getKey()).append("\": [");

            List<KeywordIndexEntry> entries = entry.getValue();
            for (int i = 0; i < entries.size(); i++) {
                KeywordIndexEntry e = entries.get(i);
                sb.append(String.format("{\"docId\":\"%s\",\"chunkId\":%d,\"tf\":%.4f}", e.getDocId(), e.getChunkId(),
                        e.getTf()));
                if (i < entries.size() - 1) {
                    sb.append(", ");
                }
            }

            sb.append("]");
            if (++keyCount < indexMap.size()) {
                sb.append(",\n");
            } else {
                sb.append("\n");
            }
        }
        sb.append("}");
        return sb.toString();
    }
}
