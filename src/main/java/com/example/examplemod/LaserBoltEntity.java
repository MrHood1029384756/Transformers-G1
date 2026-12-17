package com.example.examplemod;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

public class LaserBoltEntity extends ThrowableProjectile implements GeoEntity {
    public static final float LASER_DAMAGE = 8.0F;
    private static final int MAX_LIFETIME_TICKS = 100;

    private static final EntityDataAccessor<Boolean> DATA_BLUE =
            SynchedEntityData.defineId(LaserBoltEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> DATA_HEAVY =
            SynchedEntityData.defineId(LaserBoltEntity.class, EntityDataSerializers.BOOLEAN);

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private float damage = LASER_DAMAGE;

    public LaserBoltEntity(EntityType<? extends LaserBoltEntity> type, Level level) {
        super(type, level);
    }

    public LaserBoltEntity(Level level, LivingEntity owner, boolean blue, float damage) {
        this(level, owner, blue, damage, false);
    }

    public LaserBoltEntity(Level level, LivingEntity owner, boolean blue, float damage, boolean heavy) {
        super(TransformerRegistry.LASER_BOLT.get(),
                owner.getX(), owner.getEyeY() - 0.15D, owner.getZ(), level);
        this.setOwner(owner);
        this.entityData.set(DATA_BLUE, blue);
        this.entityData.set(DATA_HEAVY, heavy);
        this.damage = damage;
    }

    public boolean isBlue() {
        return this.entityData.get(DATA_BLUE);
    }

    public boolean isHeavy() {
        return this.entityData.get(DATA_HEAVY);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(DATA_BLUE, false);
        builder.define(DATA_HEAVY, false);
    }

    @Override
    protected double getDefaultGravity() {
        return 0.0D;
    }

    @Override
    public void tick() {
        super.tick();
        Vec3 motion = this.getDeltaMovement();
        if (motion.lengthSqr() > 1.0E-6D) {
            this.setYRot((float) (Math.atan2(motion.x, motion.z) * (180.0D / Math.PI)));
            this.setXRot((float) (Math.atan2(motion.y, motion.horizontalDistance()) * (180.0D / Math.PI)));
        }
        if (this.level().isClientSide) {
            this.level().addParticle(this.isBlue() ? ParticleTypes.END_ROD : ParticleTypes.FLAME,
                    this.getX(), this.getY(), this.getZ(), 0.0D, 0.0D, 0.0D);
        } else {
            if (this.tickCount > MAX_LIFETIME_TICKS) {
                this.discard();
            }
            if (this.level() instanceof ServerLevel serverLevel) {
                serverLevel.sendParticles(this.isBlue() ? ParticleTypes.END_ROD : ParticleTypes.SMALL_FLAME,
                        this.getX(), this.getY(), this.getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
            }
        }
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        Entity hit = result.getEntity();
        if (hit != this.getOwner() && hit instanceof LivingEntity living) {
            DamageSource source = this.damageSources().mobProjectile(this,
                    this.getOwner() instanceof LivingEntity owner ? owner : null);
            living.hurt(source, this.damage);
            living.knockback(this.isHeavy() ? 1.2D : 0.5D, this.getX() - living.getX(), this.getZ() - living.getZ());
        }
        if (this.isHeavy()) {
            shockwave();
        }
        this.impact();
    }

    private void shockwave() {
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        serverLevel.sendParticles(ParticleTypes.EXPLOSION,
                this.getX(), this.getY(), this.getZ(), 3, 0.3D, 0.3D, 0.3D, 0.0D);
        serverLevel.sendParticles(ParticleTypes.FLAME,
                this.getX(), this.getY(), this.getZ(), 30, 1.2D, 0.6D, 1.2D, 0.15D);
        for (Entity nearby : serverLevel.getEntities(this, getBoundingBox().inflate(2.5D),
                e -> e instanceof LivingEntity && e != this.getOwner())) {
            Vec3 push = nearby.position().subtract(this.position()).normalize().scale(0.8D).add(0.0D, 0.35D, 0.0D);
            nearby.push(push.x, push.y, push.z);
        }
        this.level().playSound(null, this.blockPosition(),
                net.minecraft.sounds.SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.8F, 1.1F);
    }

    @Override
    protected void onHitBlock(BlockHitResult result) {
        super.onHitBlock(result);
        this.impact();
    }

    private void impact() {
        if (!this.level().isClientSide && this.level() instanceof ServerLevel serverLevel) {
            if (this.isHeavy()) {
                shockwave();
            } else {
                serverLevel.sendParticles(this.isBlue() ? ParticleTypes.END_ROD : ParticleTypes.FLAME,
                        this.getX(), this.getY(), this.getZ(), 10, 0.15D, 0.15D, 0.15D, 0.05D);
            }
        }
        this.discard();
    }

    public void playShootSound() {
        this.level().playSound(null, this.blockPosition(),
                TransformerRegistry.LASER_SHOOT_SOUND.get(), SoundSource.PLAYERS, 1.0F, 1.0F);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }
}
