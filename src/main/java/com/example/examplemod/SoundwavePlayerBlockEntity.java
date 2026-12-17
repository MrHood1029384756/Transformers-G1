package com.example.examplemod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

public class SoundwavePlayerBlockEntity extends BlockEntity {
    private int trackIndex;
    private boolean playing;
    private SoundInstance activeSound;

    public SoundwavePlayerBlockEntity(BlockPos pos, BlockState state) {
        super(TransformerRegistry.SOUNDWAVE_PLAYER_ENTITY.get(), pos, state);
    }

    public String currentTrack() {
        var tracks = TransformerRegistry.MUSIC_TRACKS;
        return tracks.get(Math.floorMod(trackIndex, tracks.size()));
    }

    public boolean isPlaying() {
        return playing;
    }

    public void cycleTrack() {
        trackIndex = (trackIndex + 1) % TransformerRegistry.MUSIC_TRACKS.size();
        playing = true;
        setChanged();
        syncToClients();
    }

    public void stop() {
        playing = false;
        setChanged();
        syncToClients();
    }

    private void syncToClients() {
        if (level != null && !level.isClientSide) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putInt("Track", trackIndex);
        tag.putBoolean("Playing", playing);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        trackIndex = Math.floorMod(tag.getInt("Track"), TransformerRegistry.MUSIC_TRACKS.size());
        playing = tag.getBoolean("Playing");
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        CompoundTag tag = super.getUpdateTag(registries);
        tag.putInt("Track", trackIndex);
        tag.putBoolean("Playing", playing);
        return tag;
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    public static void clientTick(Level level, BlockPos pos, BlockState state, SoundwavePlayerBlockEntity be) {
        if (!level.isClientSide) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (be.playing) {
            if (be.activeSound == null || !mc.getSoundManager().isActive(be.activeSound)) {
                var sound = TransformerRegistry.MUSIC.get(be.currentTrack());
                if (sound == null) {
                    return;
                }
                SoundInstance instance = new SimpleSoundInstance(
                        sound.get().getLocation(),
                        SoundSource.RECORDS,
                        1.0F, 1.0F,
                        SoundInstance.createUnseededRandom(),
                        false, 0,
                        SoundInstance.Attenuation.LINEAR,
                        pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D,
                        true);
                mc.getSoundManager().play(instance);
                be.activeSound = instance;
            }
        } else if (be.activeSound != null) {
            mc.getSoundManager().stop(be.activeSound);
            be.activeSound = null;
        }
    }
}
