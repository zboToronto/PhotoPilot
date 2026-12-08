package com.photopilot.integration;

/** Optional observation at real model and tool execution boundaries. */
public interface ExecutionObserver {
    ExecutionObserver NONE = new ExecutionObserver() { };

    default Call model(String name, String requestBody) { return Call.NONE; }
    default Call tool(String name, String arguments) { return Call.NONE; }

    interface Call extends AutoCloseable {
        Call NONE = new Call() { };

        default void received(String output) { }
        @Override default void close() { }
    }
}
