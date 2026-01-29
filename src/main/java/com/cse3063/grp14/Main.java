package com.cse3063.grp14;

import com.cse3063.grp14.app.RagApp;

public class Main {

    public static void main(String[] args) throws Exception {
        String configPath = "src\\main\\java\\com\\cse3063\\grp14\\config.yaml";
        String question = "Etkinlik ?";

        for (int i = 0; i < args.length - 1; i++) {
            if ("--config".equals(args[i])) {
                configPath = args[i + 1];
            } else if ("--q".equals(args[i])) {
                question = args[i + 1];
            }
        }

        RagApp.run(configPath, question);
    }
}
