package com.example.examplemod.client;

import com.example.examplemod.RatchetArmorItem;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;

import java.util.UUID;

public class SoundwaveMusicSoundInstance extends AbstractTickableSoundInstance {
    private static final int NOT_FOUND_TIMEOUT_TICKS = 100;
    private final UUID ownerUuid;
    private final int startForm;
    private int notFoundTicks;

    public SoundwaveMusicSoundInstance(SoundEvent sound, UUID ownerUuid, int startForm) {
        super(sound, SoundSource.RECORDS, SoundInstance.createUnseededRandom());
        this.ownerUuid = ownerUuid;
        this.startForm = startForm;
        this.attenuation = Attenuation.LINEAR;
        this.looping = true;
        this.volume = 2.0F;
        this.delay = 0;
        this.relative = false;
        this.x = 0.0D;
        this.y = 0.0D;
        this.z = 0.0D;
    }

    @Override
    public void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            this.stop();
            return;
        }
        Player owner = mc.level.getPlayerByUUID(this.ownerUuid);
        if (owner == null) {
            if (++this.notFoundTicks > NOT_FOUND_TIMEOUT_TICKS) {
                this.stop();
            }
            return;
        }
        this.notFoundTicks = 0;
        int form = readForm(owner);
        if (form != this.startForm) {
            this.stop();
            return;
        }
        this.x = owner.getX();
        this.y = owner.getY() + Math.min(0.5D, owner.getBbHeight() * 0.5D);
        this.z = owner.getZ();
        if (mc.level.getGameTime() % 10L == 0L && !mc.isPaused()) {
            mc.level.addParticle(ParticleTypes.NOTE,
                    owner.getX() + (mc.level.random.nextDouble() - 0.5D) * 0.6D,
                    owner.getY() + 0.6D + mc.level.random.nextDouble() * 0.4D,
                    owner.getZ() + (mc.level.random.nextDouble() - 0.5D) * 0.6D,
                    0.0D, 0.0D, 0.0D);
        }
    }

    private static int readForm(Player player) {
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return 0;
        }
        CompoundTag tag = chest.getOrDefault(DataComponents.CUSTOM_DATA,
                CustomData.EMPTY).copyTag();
        return tag.getInt("Form");
    }
}
