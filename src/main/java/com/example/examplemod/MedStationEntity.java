package com.example.examplemod;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.List;
import java.util.UUID;

public class MedStationEntity extends Entity implements GeoEntity {
    public static final double HEAL_RADIUS = 6.0D;
    private static final int HEAL_INTERVAL_TICKS = 40;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private UUID ownerUUID;

    public MedStationEntity(EntityType<? extends MedStationEntity> type, Level level) {
        super(type, level);
        this.setInvulnerable(true);
    }

    public void setOwner(Player player) {
        this.ownerUUID = player.getUUID();
    }

    public UUID getOwnerUUID() {
        return this.ownerUUID;
    }

    @Override
    public void tick() {
        super.tick();
        this.setDeltaMovement(0.0D, 0.0D, 0.0D);
        if (this.level().isClientSide) {
            if (this.tickCount % 20 == 0) {
                this.level().addParticle(ParticleTypes.HEART,
                        this.getX(), this.getY() + 2.2D, this.getZ(), 0.0D, 0.02D, 0.0D);
            }
            return;
        }
        if (this.tickCount % HEAL_INTERVAL_TICKS == 0) {
            List<Player> players = this.level().getEntitiesOfClass(Player.class,
                    new AABB(this.blockPosition()).inflate(HEAL_RADIUS, HEAL_RADIUS, HEAL_RADIUS),
                    p -> p.isAlive() && p.equals(this.level().getPlayerByUUID(this.ownerUUID))
                            || (this.ownerUUID == null && p.isAlive()));
            Player owner = this.level().getPlayerByUUID(this.ownerUUID);
            if (owner != null && owner.isAlive()
                    && owner.distanceToSqr(this) <= HEAL_RADIUS * HEAL_RADIUS) {
                owner.addEffect(new MobEffectInstance(MobEffects.REGENERATION,
                        HEAL_INTERVAL_TICKS + 20, 1, true, true));
                if (this.level() instanceof ServerLevel serverLevel) {
                    serverLevel.sendParticles(ParticleTypes.HEART,
                            owner.getX(), owner.getY() + owner.getBbHeight() + 0.3D, owner.getZ(),
                            3, 0.4D, 0.4D, 0.4D, 0.0D);
                }
            }
        }
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean canBeCollidedWith() {
        return false;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        if (tag.hasUUID("Owner")) {
            this.ownerUUID = tag.getUUID("Owner");
        }
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        if (this.ownerUUID != null) {
            tag.putUUID("Owner", this.ownerUUID);
        }
    }

    public void playDeploySound(boolean deploy) {
        this.level().playSound(null, this.blockPosition(),
                deploy ? SoundEvents.BEACON_ACTIVATE : SoundEvents.BEACON_DEACTIVATE,
                SoundSource.BLOCKS, 1.0F, 1.2F);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }

    @Override
    public double getTick(Object o) {
        return this.tickCount;
    }
}
