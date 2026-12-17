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

public final class ModAttachmentsAndNetwork {
    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS =
            DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, TransformersG1Mod.MODID);

    public record TransformerState(int transformerIndex, int form, float energon, String currentTrack,
                                   boolean ratchetEquipped) {
        public static final Codec<TransformerState> CODEC = RecordCodecBuilder.create(instance -> instance.group(
                Codec.INT.fieldOf("transformer").forGetter(TransformerState::transformerIndex),
                Codec.INT.fieldOf("form").forGetter(TransformerState::form),
                Codec.FLOAT.fieldOf("energon").forGetter(TransformerState::energon),
                Codec.STRING.optionalFieldOf("track", "").forGetter(TransformerState::currentTrack),
                Codec.BOOL.optionalFieldOf("ratchet_equipped", false).forGetter(TransformerState::ratchetEquipped)
        ).apply(instance, TransformerState::new));

        public static final TransformerState DEFAULT = new TransformerState(0, 0, 100.0F, "", false);

        public TransformerState withEnergon(float value) {
            return new TransformerState(transformerIndex, form, value, currentTrack, ratchetEquipped);
        }

        public TransformerState withForm(int value) {
            return new TransformerState(transformerIndex, value, energon, currentTrack, ratchetEquipped);
        }

        public TransformerState withTransformer(int index) {
            return new TransformerState(index, form, energon, currentTrack, ratchetEquipped);
        }

        public TransformerState withTrack(String value) {
            return new TransformerState(transformerIndex, form, energon, value, ratchetEquipped);
        }

        public TransformerState withRatchetEquipped(boolean value) {
            return new TransformerState(transformerIndex, form, energon, currentTrack, value);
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

    public record EnergonSyncPayload(float energon, int form) implements CustomPacketPayload {
        public static final Type<EnergonSyncPayload> TYPE =
                new Type<>(rl("energon_sync"));
        public static final StreamCodec<FriendlyByteBuf, EnergonSyncPayload> STREAM_CODEC =
                StreamCodec.composite(
                        ByteBufCodecs.FLOAT, EnergonSyncPayload::energon,
                        ByteBufCodecs.VAR_INT, EnergonSyncPayload::form,
                        EnergonSyncPayload::new);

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
        registrar.playToClient(EnergonSyncPayload.TYPE, EnergonSyncPayload.STREAM_CODEC,
                TransformerActionHandler::handleEnergonSyncOnClient);
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
