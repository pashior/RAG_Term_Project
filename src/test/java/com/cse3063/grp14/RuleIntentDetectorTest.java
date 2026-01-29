package com.cse3063.grp14;

import com.cse3063.grp14.strategy.RuleIntentDetector;
import com.cse3063.grp14.interfaces.IntentDetector;
import com.cse3063.grp14.model.AppConfig;
import com.cse3063.grp14.model.Intent;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.assertEquals;

public class RuleIntentDetectorTest {

    private AppConfig createConfigForIntent() {
        AppConfig config = new AppConfig();

        // intentRules
        Map<String, List<String>> intentRules = new HashMap<>();
        intentRules.put("REGISTRATION",
                Arrays.asList("kayıt", "kayıt ol", "kayıt yenileme", "kayıt işlemi", "ders seçimi", "başvuru"));
        intentRules.put("STAFF_LOOKUP",
                Arrays.asList("danışman", "hoca", "advisor", "office", "ofis", "öğretim görevlisi"));
        intentRules.put("COURSE",
                Arrays.asList("ders", "syllabus", "içerik", "curriculum", "prerequisite"));
        intentRules.put("POLICY",
                Arrays.asList("yönetmelik", "kural", "ceza", "disiplin", "policy", "regulation"));

        config.setIntentRules(intentRules);

        // intentPriority
        config.setIntentPriority(
                Arrays.asList("REGISTRATION", "STAFF_LOOKUP", "COURSE", "POLICY"));

        config.setStopwords(Collections.emptyList());
        config.setParams(Collections.emptyMap());

        return config;
    }

    @Test
    void testRegistrationIntent() {
        AppConfig config = createConfigForIntent();
        IntentDetector det = new RuleIntentDetector(config);

        String q = "kayıt yenileme nasıl oluyor";
        Intent intent = det.detect(q);

        assertEquals(Intent.REGISTRATION, intent);
    }

    @Test
    void testStaffLookupIntent() {
        AppConfig config = createConfigForIntent();
        IntentDetector det = new RuleIntentDetector(config);

        String q = "danışmanım kim acaba";
        Intent intent = det.detect(q);

        assertEquals(Intent.STAFF_LOOKUP, intent);
    }

    @Test
    void testCourseIntent() {
        AppConfig config = createConfigForIntent();
        IntentDetector det = new RuleIntentDetector(config);

        String q = "ders içeriklerini nereden görebilirim";
        Intent intent = det.detect(q);

        assertEquals(Intent.COURSE, intent);
    }

    @Test
    void testPolicyIntent() {
        AppConfig config = createConfigForIntent();
        IntentDetector det = new RuleIntentDetector(config);

        String q = "yönetmelik nerede bulabilirim";
        Intent intent = det.detect(q);

        assertEquals(Intent.POLICY, intent);
    }

    @Test
    void testUnknownIntentWhenNoMatch() {
        AppConfig config = createConfigForIntent();
        IntentDetector det = new RuleIntentDetector(config);

        String q = "okulun yanındaki kafe kaçta açılıyor";
        Intent intent = det.detect(q);

        assertEquals(Intent.UNKNOWN, intent);
    }
}
