package com.cse3063.grp14.model;

import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.constructor.Constructor;
import org.yaml.snakeyaml.error.YAMLException;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;

public class ConfigLoader {

    public AppConfig loadConfig(String filePath) {
        File configFile = new File(filePath);
        if (!configFile.exists()) {
            throw new RuntimeException("ERROR: Config file not found at path: " + filePath);
        }

        LoaderOptions options = new LoaderOptions();

        Constructor constructor = new Constructor(AppConfig.class, options);

        Yaml yaml = new Yaml(constructor);

        try (InputStream inputStream = new FileInputStream(configFile)) {
            AppConfig config = yaml.load(inputStream);

            if (config == null) {
                throw new RuntimeException("ERROR: Config file was empty or could not be parsed.");
            }

            return config;

        } catch (YAMLException e) {
            throw new RuntimeException("ERROR: Invalid YAML syntax. " + e.getMessage(), e);
        } catch (IOException e) {
            throw new RuntimeException("ERROR: IO issue while reading config file.", e);
        }
    }
}