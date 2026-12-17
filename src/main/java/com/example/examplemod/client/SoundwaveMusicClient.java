package com.example.examplemod.client;

import com.example.examplemod.ModAttachmentsAndNetwork;
import com.example.examplemod.RatchetArmorItem;
import com.example.examplemod.TransformerRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class SoundwaveMusicClient {
    private static final Map<UUID, SoundwaveMusicSoundInstance> ACTIVE = new ConcurrentHashMap<>();

    private SoundwaveMusicClient() {
    }

    public static void onBroadcast(ModAttachmentsAndNetwork.MusicBroadcastPayload payload) {
        if (payload.play()) {
            start(payload.player(), payload.track());
        } else {
            stop(payload.player());
        }
    }

    private static void start(UUID ownerUuid, String track) {
        stop(ownerUuid);
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        var soundSupplier = TransformerRegistry.MUSIC.get(track);
        if (soundSupplier == null) {
            return;
        }
        Player owner = mc.level.getPlayerByUUID(ownerUuid);
        if (owner == null) {
            return;
        }
        SoundwaveMusicSoundInstance instance =
                new SoundwaveMusicSoundInstance(soundSupplier.get(), ownerUuid, readForm(owner));
        ACTIVE.put(ownerUuid, instance);
        mc.getSoundManager().play(instance);
    }

    private static void stop(UUID ownerUuid) {
        SoundwaveMusicSoundInstance instance = ACTIVE.remove(ownerUuid);
        if (instance != null) {
            Minecraft.getInstance().getSoundManager().stop(instance);
        }
    }

    public static void clearAll() {
        for (UUID uuid : ACTIVE.keySet()) {
            stop(uuid);
        }
    }

    public static void showTrackMessage(UUID ownerUuid, String track) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && mc.player.getUUID().equals(ownerUuid)) {
            mc.player.displayClientMessage(
                    Component.translatable("command.transformers_g1.music_playing", track), true);
        }
    }

    public static int readForm(Player player) {
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return 0;
        }
        CompoundTag tag = chest.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        return tag.getInt("Form");
    }
}
