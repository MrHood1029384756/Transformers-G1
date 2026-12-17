package com.g1transformers.mod;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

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

    public record MeleeAttackPayload() implements CustomPacketPayload {
        public static final MeleeAttackPayload INSTANCE = new MeleeAttackPayload();
        public static final Type<MeleeAttackPayload> TYPE =
                new Type<>(G1TransformersMod.id("melee_attack"));
        public static final StreamCodec<FriendlyByteBuf, MeleeAttackPayload> STREAM_CODEC =
                StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record RangedAttackPayload() implements CustomPacketPayload {
        public static final RangedAttackPayload INSTANCE = new RangedAttackPayload();
        public static final Type<RangedAttackPayload> TYPE =
                new Type<>(G1TransformersMod.id("ranged_attack"));
        public static final StreamCodec<FriendlyByteBuf, RangedAttackPayload> STREAM_CODEC =
                StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record SpecialAbilityPayload() implements CustomPacketPayload {
        public static final SpecialAbilityPayload INSTANCE = new SpecialAbilityPayload();
        public static final Type<SpecialAbilityPayload> TYPE =
                new Type<>(G1TransformersMod.id("special_ability"));
        public static final StreamCodec<FriendlyByteBuf, SpecialAbilityPayload> STREAM_CODEC =
                StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record SyncDataPayload(int targetId, int character, boolean vehicle, boolean hasTrailer,
                                  int weaponMode, int weaponTimer) implements CustomPacketPayload {
        public static final Type<SyncDataPayload> TYPE =
                new Type<>(G1TransformersMod.id("sync_data"));
        public static final StreamCodec<FriendlyByteBuf, SyncDataPayload> STREAM_CODEC =
                StreamCodec.composite(
                        ByteBufCodecs.VAR_INT, SyncDataPayload::targetId,
                        ByteBufCodecs.VAR_INT, SyncDataPayload::character,
                        ByteBufCodecs.BOOL, SyncDataPayload::vehicle,
                        ByteBufCodecs.BOOL, SyncDataPayload::hasTrailer,
                        ByteBufCodecs.VAR_INT, SyncDataPayload::weaponMode,
                        ByteBufCodecs.VAR_INT, SyncDataPayload::weaponTimer,
                        SyncDataPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayloads(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(TransformTogglePayload.TYPE, TransformTogglePayload.STREAM_CODEC,
                ServerEvents::handleTransformToggle);
        registrar.playToServer(MeleeAttackPayload.TYPE, MeleeAttackPayload.STREAM_CODEC,
                ServerEvents::handleMeleeAttack);
        registrar.playToServer(RangedAttackPayload.TYPE, RangedAttackPayload.STREAM_CODEC,
                ServerEvents::handleRangedAttack);
        registrar.playToServer(SpecialAbilityPayload.TYPE, SpecialAbilityPayload.STREAM_CODEC,
                ServerEvents::handleSpecialAbility);
        registrar.playToClient(SyncDataPayload.TYPE, SyncDataPayload.STREAM_CODEC,
                com.g1transformers.mod.client.ClientState::handleSync);
    }

    private ModNetwork() {
    }
}
