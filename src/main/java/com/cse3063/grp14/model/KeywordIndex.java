package com.cse3063.grp14.model;

import java.util.Map;
import java.util.List;

public class KeywordIndex {
    private Map<String, List<Object>> indexMap;

    public KeywordIndex(Map<String, List<Object>> indexMap) {
        this.indexMap = indexMap;
    }

    public KeywordIndex() {
    }

    public Map<String, List<Object>> getIndexMap() {
        return indexMap;
    }

    public void setIndexMap(Map<String, List<Object>> indexMap) {
        this.indexMap = indexMap;
    }
}
