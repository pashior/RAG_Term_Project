package com.cse3063.grp14.model;

import java.util.*;
import com.cse3063.grp14.interfaces.Retriever;

/*
 * Retrieves chunks based on keyword match.
 * Score = sum of TF values of matched keywords (scaled to int)
 * Tie-break: score DESC → docId ASC → chunkId ASC
 */
public class KeywordRetriever implements Retriever {

    private static final int TOP_K = 10;
    
    @Override
    public List<Hit> retrieve(List<String> queryTerms, KeywordIndex index) {
        Map<String, List<Object>> rawIndex = index.getIndexMap();
        if (queryTerms == null || rawIndex == null) {
            return Collections.emptyList();
        }

        // (docId,chunkId) → accumulated score
        Map<String, Hit> hitMap = new HashMap<>();

        for (String term : queryTerms) {
            if (term == null)
                continue;

            List<Object> entries = rawIndex.get(term);
            if (entries == null)
                continue;

            for (Object obj : entries) {
                if (!(obj instanceof KeywordIndexEntry))
                    continue;
                KeywordIndexEntry kie = (KeywordIndexEntry) obj;

                String key = kie.getDocId() + "#" + kie.getChunkId();
                Hit h = hitMap.computeIfAbsent(key, k -> {
                    Hit newHit = new Hit();
                    newHit.setDocId(kie.getDocId());
                    newHit.setChunkId(kie.getChunkId());
                    newHit.setScore(0);
                    newHit.setText(kie.getText());
                    return newHit;
                });

                // Add TF scaled up (0.0–1.0 ⇒ multiply by 1000 to preserve ordering)
                int scaled = (int) Math.round(kie.getTf() * 1000);
                h.setScore(h.getScore() + scaled);
            }
        }

        List<Hit> hits = new ArrayList<>(hitMap.values());

        // Deterministic tie-breaking
        hits.sort((a, b) -> {
            int cmp = Integer.compare(b.getScore(), a.getScore());
            if (cmp != 0)
                return cmp;

            cmp = a.getDocId().compareTo(b.getDocId());
            if (cmp != 0)
                return cmp;

            return Integer.compare(a.getChunkId(), b.getChunkId());
        });

        // Top K
        if (hits.size() > TOP_K) {
            return hits.subList(0, TOP_K);
        }
        return hits;
    }
}
