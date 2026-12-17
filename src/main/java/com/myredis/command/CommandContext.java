package com.myredis.command;

import com.myredis.storage.StorageEngine;
import com.myredis.expiration.ExpirationManager;
import com.myredis.persistence.PersistenceManager;
import com.myredis.observability.ServerMetrics;
import java.util.List;

/** Immutable arguments and shared services available during one command execution. */
public record CommandContext(List<String> arguments, StorageEngine storage, ExpirationManager expiration,
                             PersistenceManager persistence, ServerMetrics metrics) {
    public CommandContext {
        arguments = List.copyOf(arguments);
        if (storage == null) {
            throw new IllegalArgumentException("storage is required");
        }
        if (expiration == null) {
            throw new IllegalArgumentException("expiration is required");
        }
        if (persistence == null) throw new IllegalArgumentException("persistence is required");
        if (metrics == null) throw new IllegalArgumentException("metrics are required");
    }
}
