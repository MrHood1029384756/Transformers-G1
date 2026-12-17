package com.example.examplemod;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.UUID;

public class SeatEntity extends Entity {
    private UUID owner;
    private double offsetX;
    private double offsetY;
    private double offsetZ;

    public SeatEntity(EntityType<? extends SeatEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    public SeatEntity(Level level, Player owner, double offsetX, double offsetY, double offsetZ) {
        this(TransformerRegistry.SEAT_ENTITY.get(), level);
        this.owner = owner.getUUID();
        this.offsetX = offsetX;
        this.offsetY = offsetY;
        this.offsetZ = offsetZ;
        followOwner(owner);
    }

    public UUID getOwnerUUID() {
        return this.owner;
    }

    public double offsetX() {
        return this.offsetX;
    }

    public double offsetY() {
        return this.offsetY;
    }

    public double offsetZ() {
        return this.offsetZ;
    }

    private void followOwner(Player owner) {
        float yawRad = owner.getYRot() * ((float) Math.PI / 180F);
        double fx = -Math.sin(yawRad);
        double fz = Math.cos(yawRad);
        double rx = -Math.cos(yawRad);
        double rz = -Math.sin(yawRad);
        setPos(owner.getX() + rx * offsetX + fx * offsetZ,
                owner.getY() + offsetY,
                owner.getZ() + rz * offsetX + fz * offsetZ);
        setYRot(owner.getYRot());
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            return;
        }
        Entity found = null;
        if (owner != null && level() instanceof ServerLevel serverLevel) {
            found = serverLevel.getEntity(owner);
        }
        if (!(found instanceof Player ownerPlayer)
                || !ownerPlayer.isAlive()
                || !ownerPlayer.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()
                || ownerPlayer.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).form() != 1) {
            ejectPassengers();
            discard();
            return;
        }
        followOwner(ownerPlayer);
        if (getPassengers().isEmpty() && level() instanceof ServerLevel serverLevel && random.nextInt(40) == 0) {
            serverLevel.sendParticles(ParticleTypes.SMOKE,
                    getX(), getY() + 0.3D, getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }

    public void ejectPassengers() {
        for (Entity passenger : getPassengers()) {
            passenger.stopRiding();
            if (passenger instanceof LivingEntity living) {
                living.refreshDimensions();
            }
        }
    }

    @Override
    protected void positionRider(Entity passenger, net.minecraft.world.entity.Entity.MoveFunction positionFn) {
        positionFn.accept(passenger, getX(), getY(), getZ());
        if (passenger instanceof LivingEntity living) {
            living.setYBodyRot(getYRot());
        }
    }

    @Override
    public boolean canRiderInteract() {
        return true;
    }

    @Override
    public boolean canAddPassenger(Entity passenger) {
        return getPassengers().isEmpty();
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isInvulnerableTo(net.minecraft.world.damagesource.DamageSource source) {
        return true;
    }

    @Override
    public boolean hurt(net.minecraft.world.damagesource.DamageSource source, float amount) {
        return false;
    }

    @Override
    public boolean canBeCollidedWith() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity passenger) {
        return passenger.position();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        if (tag.hasUUID("Owner")) {
            this.owner = tag.getUUID("Owner");
        }
        this.offsetX = tag.getDouble("OffX");
        this.offsetY = tag.getDouble("OffY");
        this.offsetZ = tag.getDouble("OffZ");
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        if (this.owner != null) {
            tag.putUUID("Owner", this.owner);
        }
        tag.putDouble("OffX", this.offsetX);
        tag.putDouble("OffY", this.offsetY);
        tag.putDouble("OffZ", this.offsetZ);
    }

    @Override
    public void remove(RemovalReason reason) {
        ejectPassengers();
        super.remove(reason);
    }
}
