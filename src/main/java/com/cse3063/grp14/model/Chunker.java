package com.cse3063.grp14.model;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.*;

public class Chunker {
    // PDF/Web document loading
    private String loadDocument(String filePath) throws IOException {
        return new String(Files.readAllBytes(Paths.get(filePath)));
    }

    // Normalization: Lowercase and punctuation cleaning
    private String normalize(String text) {
        if (text == null) {
            return "";
        }

        // Convert to lowercase
        String normalized = text.toLowerCase();

        // Remove punctuation (Keep only letters, digits, and spaces)
        // Regex: Remove anything not in [a-z0-9\s]
        normalized = normalized.replaceAll("[^a-zğüşö\u0131çİĞÜŞÖÇ.!?0-9\\s]", "");

        // Reduce multiple spaces to a single space (Optional but good for clean
        // indexing)
        normalized = normalized.replaceAll("\\s+", " ");

        return normalized.trim();
    }

    // Chunking: Sliding window
    public List<Chunk> createChunks(String filePath, String docId, int chunkSize, int overlap) throws IOException {
        String loadedDocument = loadDocument(filePath);
        String text = normalize(loadedDocument);
        List<Chunk> chunks = new ArrayList<>();
        int textLen = text.length();
        int step = chunkSize - overlap;
        int chunkIdCounter = 0;

        for (int i = 0; i < textLen; i += step) {
            int end = Math.min(i + chunkSize, textLen);

            // Get the chunk text
            String windowText = text.substring(i, end);

            // Ignore very small chunks
            if (windowText.length() < 10) {
                break;
            }

            chunks.add(new Chunk(docId, chunkIdCounter++, windowText, i, end));

            // Prevent infinite loop (if step <= 0)
            if (end == textLen) {
                break;
            }
        }
        return chunks;
    }
}
