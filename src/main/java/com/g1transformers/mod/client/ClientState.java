package com.g1transformers.mod.client;

import com.g1transformers.mod.ModNetwork;
import com.g1transformers.mod.TransformerCharacter;
import com.g1transformers.mod.TransformerData;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class ClientState {
    private static final Map<UUID, TransformerData> STATE = new ConcurrentHashMap<>();

    public static void handleSync(ModNetwork.SyncDataPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> STATE.put(payload.player(),
                new TransformerData(TransformerCharacter.byIndex(payload.character()), payload.vehicle(), 0)));
    }

    public static TransformerData get(UUID playerId) {
        return STATE.getOrDefault(playerId, TransformerData.DEFAULT);
    }

    public static void clear(UUID playerId) {
        STATE.remove(playerId);
    }

    private ClientState() {
    }
}
