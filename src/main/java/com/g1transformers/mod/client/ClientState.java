package com.g1transformers.mod.client;

import com.g1transformers.mod.ModNetwork;
import com.g1transformers.mod.TransformerCharacter;
import com.g1transformers.mod.TransformerData;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

public final class ClientState {
    private static final Map<Integer, TransformerData> STATE = new ConcurrentHashMap<>();

    public static void handleSync(ModNetwork.SyncDataPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            TransformerData previous = STATE.get(payload.targetId());
            STATE.put(payload.targetId(),
                    new TransformerData(TransformerCharacter.byIndex(payload.character()), payload.vehicle(),
                            0, payload.hasTrailer(), payload.weaponMode(), payload.weaponTimer(),
                            payload.combatMode()));
            if (context.player() != null && context.player().getId() == payload.targetId()
                    && (previous == null || previous.isVehicle() != payload.vehicle())) {
                context.player().refreshDimensions();
            }
        });
    }

    public static TransformerData get(int entityId) {
        return STATE.getOrDefault(entityId, TransformerData.DEFAULT);
    }

    public static void clear(int entityId) {
        STATE.remove(entityId);
    }

    private ClientState() {
    }
}
