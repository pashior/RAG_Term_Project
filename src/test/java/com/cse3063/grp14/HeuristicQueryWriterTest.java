package com.cse3063.grp14;

import com.cse3063.grp14.strategy.HeuristicQueryWriter;
import com.cse3063.grp14.interfaces.QueryWriter;
import com.cse3063.grp14.model.AppConfig;
import com.cse3063.grp14.model.Intent;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.assertEquals;

public class HeuristicQueryWriterTest {

    private AppConfig baseConfigForQuery() {
        AppConfig config = new AppConfig();

        // Stopwords
        config.setStopwords(Arrays.asList("nasıl", "nerede", "ben", "bir", "acaba"));

        // params
        Map<String, Object> params = new HashMap<>();
        params.put("maxQueryTerms", 5);
        params.put("enableSuffixTrim", true);
        params.put("suffixes", Arrays.asList("ler", "lar", "ları", "leri"));

        // intentBoosters
        Map<String, List<String>> boosters = new HashMap<>();
        boosters.put("STAFF_LOOKUP",
                Arrays.asList("advisor", "staff", "office"));
        boosters.put("COURSE",
                Arrays.asList("course", "syllabus", "prerequisite"));

        params.put("intentBoosters", boosters);

        config.setParams(params);

        config.setIntentRules(Collections.emptyMap());
        config.setIntentPriority(Collections.emptyList());

        return config;
    }

    @Test
    void testStopwordRemoval() {
        AppConfig config = baseConfigForQuery();
        QueryWriter writer = new HeuristicQueryWriter(config);

        String q = "Ben bir danışman nasıl bulabilirim acaba";
        List<String> terms = writer.write(q, Intent.STAFF_LOOKUP);

        List<String> expected = Arrays.asList("danışman", "bulabilirim", "advisor", "staff", "office");

        assertEquals(expected, terms);
    }

    @Test
    void testStemmingToggleEnabled() {
        AppConfig config = baseConfigForQuery();
        // suffixTrim zaten true ve suffixes = ["ler","lar","ları","leri"]

        QueryWriter writer = new HeuristicQueryWriter(config);

        String q = "öğrenciler danışmanlar";
        List<String> terms = writer.write(q, Intent.COURSE);

        List<String> expected = Arrays.asList(
                "öğrenci", "danışman", "course", "syllabus", "prerequisite");

        assertEquals(expected, terms);
    }

    @Test
    void testMaxQueryTermsAndBoosters() {
        AppConfig config = baseConfigForQuery();
        QueryWriter writer = new HeuristicQueryWriter(config);

        String q = "Murat Can Ganiz in ofis nerede acaba";
        List<String> terms = writer.write(q, Intent.STAFF_LOOKUP);

        List<String> expected = Arrays.asList(
                "murat", "can", "ganiz", "in", "ofis",
                "advisor", "staff", "office");

        assertEquals(expected, terms);
    }
}
