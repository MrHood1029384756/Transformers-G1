package com.g1transformers.mod;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

import java.util.UUID;

public final class ModNetwork {
    public record TransformTogglePayload() implements CustomPacketPayload {
        public static final TransformTogglePayload INSTANCE = new TransformTogglePayload();
        public static final Type<TransformTogglePayload> TYPE =
                new Type<>(G1TransformersMod.id("transform_toggle"));
        public static final StreamCodec<FriendlyByteBuf, TransformTogglePayload> STREAM_CODEC =
                StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record CycleCharacterPayload() implements CustomPacketPayload {
        public static final CycleCharacterPayload INSTANCE = new CycleCharacterPayload();
        public static final Type<CycleCharacterPayload> TYPE =
                new Type<>(G1TransformersMod.id("cycle_character"));
        public static final StreamCodec<FriendlyByteBuf, CycleCharacterPayload> STREAM_CODEC =
                StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record SetCharacterPayload(String character) implements CustomPacketPayload {
        public static final Type<SetCharacterPayload> TYPE =
                new Type<>(G1TransformersMod.id("set_character"));
        public static final StreamCodec<FriendlyByteBuf, SetCharacterPayload> STREAM_CODEC =
                StreamCodec.composite(ByteBufCodecs.STRING_UTF8, SetCharacterPayload::character, SetCharacterPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record BoostPayload(boolean active) implements CustomPacketPayload {
        public static final Type<BoostPayload> TYPE =
                new Type<>(G1TransformersMod.id("boost"));
        public static final StreamCodec<FriendlyByteBuf, BoostPayload> STREAM_CODEC =
                StreamCodec.composite(ByteBufCodecs.BOOL, BoostPayload::active, BoostPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record SyncDataPayload(UUID player, int character, boolean vehicle) implements CustomPacketPayload {
        public static final Type<SyncDataPayload> TYPE =
                new Type<>(G1TransformersMod.id("sync_data"));
        public static final StreamCodec<FriendlyByteBuf, SyncDataPayload> STREAM_CODEC =
                StreamCodec.of(
                        (buf, payload) -> {
                            buf.writeUUID(payload.player());
                            buf.writeVarInt(payload.character());
                            buf.writeBoolean(payload.vehicle());
                        },
                        buf -> new SyncDataPayload(buf.readUUID(), buf.readVarInt(), buf.readBoolean()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayloads(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(TransformTogglePayload.TYPE, TransformTogglePayload.STREAM_CODEC,
                ServerEvents::handleTransformToggle);
        registrar.playToServer(CycleCharacterPayload.TYPE, CycleCharacterPayload.STREAM_CODEC,
                ServerEvents::handleCycleCharacter);
        registrar.playToServer(SetCharacterPayload.TYPE, SetCharacterPayload.STREAM_CODEC,
                ServerEvents::handleSetCharacter);
        registrar.playToServer(BoostPayload.TYPE, BoostPayload.STREAM_CODEC,
                ServerEvents::handleBoost);
        registrar.playToClient(SyncDataPayload.TYPE, SyncDataPayload.STREAM_CODEC,
                com.g1transformers.mod.client.ClientState::handleSync);
    }

    private ModNetwork() {
    }
}
