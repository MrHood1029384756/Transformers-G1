package com.example.examplemod;

import com.example.examplemod.client.EnergonHudAndCamera;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.List;

public final class TransformerActionHandler {
    public static final float ENERGON_MAX = 100.0F;
    public static final float TRANSFORM_COST = 5.0F;
    public static final float ENERGON_RATION_VALUE = 25.0F;

    private TransformerActionHandler() {
    }

    public static void handleTransformOnServer(ModAttachmentsAndNetwork.TransformPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> transformPlayer(context.player(), payload.targetForm()));
    }

    public static boolean transformPlayer(Player player, int targetForm) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (state.energon() < TRANSFORM_COST) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.no_energon"), true);
            return false;
        }
        int newForm = targetForm < 0 ? (state.form() == 0 ? 1 : 0) : Math.floorMod(targetForm, 2);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withForm(newForm).withEnergon(state.energon() - TRANSFORM_COST));
        syncEnergon(player);
        if (player.getVehicle() instanceof RatchetEntity ratchet) {
            ratchet.setForm(newForm);
            ratchet.playTransformSound();
        }
        return true;
    }

    public static void handleAttackOnServer(ModAttachmentsAndNetwork.AttackPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            if (!(player.getVehicle() instanceof RatchetEntity ratchet) || ratchet.isVehicleForm()) {
                return;
            }
            AABB box = player.getBoundingBox().inflate(4.0D);
            List<LivingEntity> targets = player.level().getEntitiesOfClass(LivingEntity.class, box,
                    e -> e.isAlive() && e != player && e != ratchet && !(e instanceof RatchetEntity));
            if (!targets.isEmpty()) {
                ratchet.doHurtTarget(targets.get(0));
            }
        });
    }

    public static void handleSetTransformerOnServer(ModAttachmentsAndNetwork.SetTransformerPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withTransformer(payload.index()));
            syncEnergon(player);
        });
    }

    public static void handleMusicOnServer(ModAttachmentsAndNetwork.MusicActionPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            if (payload.action() == 1) {
                stopMusic(player);
            } else {
                String track = payload.track().isEmpty()
                        ? nextTrack(player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).currentTrack())
                        : payload.track();
                playMusic(player, track);
            }
        });
    }

    public static void playMusic(Player player, String track) {
        var sound = TransformerRegistry.MUSIC.get(track);
        if (sound == null) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withTrack(track));
        player.level().playSound(null, player.blockPosition(), sound.get(), SoundSource.RECORDS, 1.0F, 1.0F);
        player.displayClientMessage(Component.translatable("command.transformers_g1.music_playing", track), true);
    }

    public static void stopMusic(Player player) {
        player.displayClientMessage(Component.translatable("command.transformers_g1.music_stopped"), true);
    }

    public static String nextTrack(String current) {
        List<String> tracks = TransformerRegistry.MUSIC_TRACKS;
        int i = tracks.indexOf(current);
        return tracks.get((i + 1) % tracks.size());
    }

    public static void addEnergon(Player player, float amount) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        float newEnergon = Math.min(ENERGON_MAX, state.energon() + amount);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withEnergon(newEnergon));
        syncEnergon(player);
    }

    public static void setEnergon(Player player, float amount) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withEnergon(Math.clamp(amount, 0.0F, ENERGON_MAX)));
        syncEnergon(player);
    }

    public static void syncEnergon(Player player) {
        if (player instanceof ServerPlayer serverPlayer && !player.level().isClientSide) {
            ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            PacketDistributor.sendToPlayer(serverPlayer,
                    new ModAttachmentsAndNetwork.EnergonSyncPayload(state.energon(), state.form()));
        }
    }

    public static void handleEnergonSyncOnClient(ModAttachmentsAndNetwork.EnergonSyncPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> EnergonHudAndCamera.ClientState.set(payload.energon(), payload.form()));
    }

    public static void playSoundAt(Player player, BlockPos pos, net.minecraft.sounds.SoundEvent sound) {
        player.level().playSound(null, pos, sound, SoundSource.BLOCKS, 1.0F, 1.0F);
    }
}
