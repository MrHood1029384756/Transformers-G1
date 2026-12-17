package com.example.examplemod;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.NeoForgeRegistries;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.UUID;

public final class ModAttachmentsAndNetwork {
    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS =
            DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, TransformersG1Mod.MODID);

    public record TransformerState(int transformerIndex, int form, float energon, String currentTrack,
                                   boolean ratchetEquipped, CombatStance combatStance, boolean axeActive,
                                   int abilityCooldown, boolean hasTrailer) {
        private static final Codec<CombatStance> STANCE_CODEC = Codec.INT
                .xmap(index -> CombatStance.values()[Math.floorMod(index, CombatStance.values().length)],
                        CombatStance::ordinal);

        public static final Codec<TransformerState> CODEC = RecordCodecBuilder.create(instance -> instance.group(
                Codec.INT.fieldOf("transformer").forGetter(TransformerState::transformerIndex),
                Codec.INT.fieldOf("form").forGetter(TransformerState::form),
                Codec.FLOAT.fieldOf("energon").forGetter(TransformerState::energon),
                Codec.STRING.optionalFieldOf("track", "").forGetter(TransformerState::currentTrack),
                Codec.BOOL.optionalFieldOf("ratchet_equipped", false).forGetter(TransformerState::ratchetEquipped),
                STANCE_CODEC.optionalFieldOf("stance", CombatStance.NONE).forGetter(TransformerState::combatStance),
                Codec.BOOL.optionalFieldOf("axe_active", false).forGetter(TransformerState::axeActive),
                Codec.INT.optionalFieldOf("ability_cooldown", 0).forGetter(TransformerState::abilityCooldown),
                Codec.BOOL.optionalFieldOf("has_trailer", false).forGetter(TransformerState::hasTrailer)
        ).apply(instance, TransformerState::new));

        public static final TransformerState DEFAULT =
                new TransformerState(0, 0, 100.0F, "", false, CombatStance.DEFAULT, false, 0, false);

        public TransformerState withEnergon(float value) {
            return new TransformerState(transformerIndex, form, value, currentTrack,
                    ratchetEquipped, combatStance, axeActive, abilityCooldown, hasTrailer);
        }

        public TransformerState withForm(int value) {
            return new TransformerState(transformerIndex, value, energon, currentTrack,
                    ratchetEquipped, combatStance, axeActive, abilityCooldown, hasTrailer);
        }

        public TransformerState withTransformer(int index) {
            return new TransformerState(index, form, energon, currentTrack,
                    ratchetEquipped, combatStance, axeActive, abilityCooldown, hasTrailer);
        }

        public TransformerState withTrack(String value) {
            return new TransformerState(transformerIndex, form, energon, value,
                    ratchetEquipped, combatStance, axeActive, abilityCooldown, hasTrailer);
        }

        public TransformerState withRatchetEquipped(boolean value) {
            return new TransformerState(transformerIndex, form, energon, currentTrack,
                    value, combatStance, axeActive, abilityCooldown, hasTrailer);
        }

        public TransformerState withCombat(CombatStance stance, boolean axe) {
            return new TransformerState(transformerIndex, form, energon, currentTrack,
                    ratchetEquipped, stance, axe, abilityCooldown, hasTrailer);
        }

        public TransformerState withCooldown(int ticks) {
            return new TransformerState(transformerIndex, form, energon, currentTrack,
                    ratchetEquipped, combatStance, axeActive, ticks, hasTrailer);
        }

        public TransformerState withTrailer(boolean value) {
            return new TransformerState(transformerIndex, form, energon, currentTrack,
                    ratchetEquipped, combatStance, axeActive, abilityCooldown, value);
        }
    }

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<TransformerState>> TRANSFORMER_STATE =
            ATTACHMENTS.register("transformer_state", () -> AttachmentType
                    .builder(() -> TransformerState.DEFAULT)
                    .serialize(TransformerState.CODEC)
                    .copyOnDeath()
                    .build());

    public record TransformPayload(int targetForm) implements CustomPacketPayload {
        public static final TransformPayload TOGGLE = new TransformPayload(-1);
        public static final Type<TransformPayload> TYPE =
                new Type<>(rl("transform"));
        public static final StreamCodec<FriendlyByteBuf, TransformPayload> STREAM_CODEC =
                StreamCodec.composite(ByteBufCodecs.VAR_INT, TransformPayload::targetForm, TransformPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record AttackPayload() implements CustomPacketPayload {
        public static final AttackPayload INSTANCE = new AttackPayload();
        public static final Type<AttackPayload> TYPE =
                new Type<>(rl("attack"));
        public static final StreamCodec<FriendlyByteBuf, AttackPayload> STREAM_CODEC =
                StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record SetTransformerPayload(int index) implements CustomPacketPayload {
        public static final Type<SetTransformerPayload> TYPE =
                new Type<>(rl("set_transformer"));
        public static final StreamCodec<FriendlyByteBuf, SetTransformerPayload> STREAM_CODEC =
                StreamCodec.composite(ByteBufCodecs.VAR_INT, SetTransformerPayload::index, SetTransformerPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record MusicActionPayload(int action, String track) implements CustomPacketPayload {
        public static final Type<MusicActionPayload> TYPE =
                new Type<>(rl("music_action"));
        public static final StreamCodec<FriendlyByteBuf, MusicActionPayload> STREAM_CODEC =
                StreamCodec.composite(
                        ByteBufCodecs.VAR_INT, MusicActionPayload::action,
                        ByteBufCodecs.STRING_UTF8, MusicActionPayload::track,
                        MusicActionPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record SyncTransformerPayload(float energon, int form, int stance, boolean axeActive,
                                         int abilityCooldown) implements CustomPacketPayload {
        public static final Type<SyncTransformerPayload> TYPE =
                new Type<>(rl("sync_transformer"));
        public static final StreamCodec<FriendlyByteBuf, SyncTransformerPayload> STREAM_CODEC =
                StreamCodec.composite(
                        ByteBufCodecs.FLOAT, SyncTransformerPayload::energon,
                        ByteBufCodecs.VAR_INT, SyncTransformerPayload::form,
                        ByteBufCodecs.VAR_INT, SyncTransformerPayload::stance,
                        ByteBufCodecs.BOOL, SyncTransformerPayload::axeActive,
                        ByteBufCodecs.VAR_INT, SyncTransformerPayload::abilityCooldown,
                        SyncTransformerPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record StancePayload(int key) implements CustomPacketPayload {
        public static final Type<StancePayload> TYPE =
                new Type<>(rl("stance"));
        public static final StreamCodec<FriendlyByteBuf, StancePayload> STREAM_CODEC =
                StreamCodec.composite(ByteBufCodecs.VAR_INT, StancePayload::key, StancePayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record CombatActionPayload(int button) implements CustomPacketPayload {
        public static final Type<CombatActionPayload> TYPE =
                new Type<>(rl("combat_action"));
        public static final StreamCodec<FriendlyByteBuf, CombatActionPayload> STREAM_CODEC =
                StreamCodec.composite(ByteBufCodecs.VAR_INT, CombatActionPayload::button, CombatActionPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record PlayerCombatAnimPayload(UUID player, String anim) implements CustomPacketPayload {
        public static final Type<PlayerCombatAnimPayload> TYPE =
                new Type<>(rl("combat_anim"));
        public static final StreamCodec<FriendlyByteBuf, PlayerCombatAnimPayload> STREAM_CODEC =
                StreamCodec.of(
                        (buf, payload) -> {
                            buf.writeLong(payload.player().getMostSignificantBits());
                            buf.writeLong(payload.player().getLeastSignificantBits());
                            buf.writeUtf(payload.anim());
                        },
                        buf -> new PlayerCombatAnimPayload(
                                new UUID(buf.readLong(), buf.readLong()), buf.readUtf()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record DamageState(java.util.List<Integer> parts) {
        public static final DamageState DEFAULT = new DamageState(java.util.Collections.nCopies(12, 0));

        public int level(int index) {
            return index >= 0 && index < parts.size() ? parts.get(index) : 0;
        }

        public DamageState withPart(int index, int value) {
            java.util.List<Integer> copy = new java.util.ArrayList<>(parts);
            copy.set(index, Math.max(0, Math.min(3, value)));
            return new DamageState(java.util.List.copyOf(copy));
        }
    }

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<DamageState>> DAMAGE_STATE =
            ATTACHMENTS.register("damage_state", () -> AttachmentType
                    .builder(() -> DamageState.DEFAULT)
                    .serialize(RecordCodecBuilder.create(instance -> instance.group(
                            Codec.INT.listOf().fieldOf("parts").forGetter(DamageState::parts)
                    ).apply(instance, DamageState::new)))
                    .build());

    public record SyncDamagePayload(java.util.UUID player, int[] levels) implements CustomPacketPayload {
        public static final Type<SyncDamagePayload> TYPE =
                new Type<>(rl("sync_damage"));
        public static final StreamCodec<FriendlyByteBuf, SyncDamagePayload> STREAM_CODEC =
                StreamCodec.of(
                        (buf, payload) -> {
                            buf.writeLong(payload.player().getMostSignificantBits());
                            buf.writeLong(payload.player().getLeastSignificantBits());
                            for (int i = 0; i < 12; i++) {
                                buf.writeByte(Math.max(0, Math.min(3, payload.levels()[i])));
                            }
                        },
                        buf -> {
                            java.util.UUID player = new UUID(buf.readLong(), buf.readLong());
                            int[] levels = new int[12];
                            for (int i = 0; i < 12; i++) {
                                levels[i] = buf.readByte();
                            }
                            return new SyncDamagePayload(player, levels);
                        });

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record MusicBroadcastPayload(UUID player, String track, boolean play) implements CustomPacketPayload {
        public static final Type<MusicBroadcastPayload> TYPE =
                new Type<>(rl("music_broadcast"));
        public static final StreamCodec<FriendlyByteBuf, MusicBroadcastPayload> STREAM_CODEC =
                StreamCodec.of(
                        (buf, payload) -> {
                            buf.writeLong(payload.player().getMostSignificantBits());
                            buf.writeLong(payload.player().getLeastSignificantBits());
                            buf.writeUtf(payload.track());
                            buf.writeBoolean(payload.play());
                        },
                        buf -> new MusicBroadcastPayload(
                                new UUID(buf.readLong(), buf.readLong()), buf.readUtf(), buf.readBoolean()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    private ModAttachmentsAndNetwork() {
    }

    public static void registerPayloads(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(TransformPayload.TYPE, TransformPayload.STREAM_CODEC,
                TransformerActionHandler::handleTransformOnServer);
        registrar.playToServer(AttackPayload.TYPE, AttackPayload.STREAM_CODEC,
                TransformerActionHandler::handleAttackOnServer);
        registrar.playToServer(SetTransformerPayload.TYPE, SetTransformerPayload.STREAM_CODEC,
                TransformerActionHandler::handleSetTransformerOnServer);
        registrar.playToServer(MusicActionPayload.TYPE, MusicActionPayload.STREAM_CODEC,
                TransformerActionHandler::handleMusicOnServer);
        registrar.playToServer(StancePayload.TYPE, StancePayload.STREAM_CODEC,
                CombatSystem::handleStanceKeyOnServer);
        registrar.playToServer(CombatActionPayload.TYPE, CombatActionPayload.STREAM_CODEC,
                CombatSystem::handleCombatActionOnServer);
        registrar.playToClient(SyncTransformerPayload.TYPE, SyncTransformerPayload.STREAM_CODEC,
                TransformerActionHandler::handleStateSyncOnClient);
        registrar.playToClient(PlayerCombatAnimPayload.TYPE, PlayerCombatAnimPayload.STREAM_CODEC,
                CombatSystem::handleCombatAnimOnClient);
        registrar.playToClient(MusicBroadcastPayload.TYPE, MusicBroadcastPayload.STREAM_CODEC,
                TransformerActionHandler::handleMusicBroadcastOnClient);
        registrar.playToClient(SyncDamagePayload.TYPE, SyncDamagePayload.STREAM_CODEC,
                com.example.examplemod.client.DamageDecals::handleSync);
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
