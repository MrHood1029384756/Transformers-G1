package com.example.examplemod;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.animation.PlayState;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

public class RatchetEntity extends PathfinderMob implements GeoEntity {
    public static final int FORM_ROBOT = 0;
    public static final int FORM_VEHICLE = 1;
    public static final String ANIM_CONTROLLER = "main";

    private static final EntityDataAccessor<Integer> DATA_FORM =
            SynchedEntityData.defineId(RatchetEntity.class, EntityDataSerializers.INT);

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private int transformCooldown;
    private int attackAnimationTimer;

    public RatchetEntity(EntityType<? extends PathfinderMob> type, Level level) {
        super(type, level);
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 100.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.3D)
                .add(Attributes.FOLLOW_RANGE, 32.0D)
                .add(Attributes.ATTACK_DAMAGE, 8.0D)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.8D);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.2D, true));
        this.goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.8D));
        this.goalSelector.addGoal(4, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(5, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(DATA_FORM, FORM_ROBOT);
    }

    public int getForm() {
        return this.entityData.get(DATA_FORM);
    }

    public void setForm(int form) {
        this.entityData.set(DATA_FORM, Mth.clamp(form, 0, 1));
        this.refreshDimensions();
    }

    public boolean isVehicleForm() {
        return getForm() == FORM_VEHICLE;
    }

    public void playTransformSound() {
        this.playSound(TransformerRegistry.RATCHET.transformSound().get(), 1.6F, 1.0F);
    }

    @Override
    public EntityDimensions getDefaultDimensions(Pose pose) {
        TransformerData data = TransformerRegistry.RATCHET;
        return isVehicleForm()
                ? EntityDimensions.scalable(data.vehicleWidth(), data.vehicleHeight())
                : EntityDimensions.scalable(data.robotWidth(), data.robotHeight());
    }

    @Override
    public void tick() {
        super.tick();
        if (this.transformCooldown > 0) {
            this.transformCooldown--;
        }
        if (this.attackAnimationTimer > 0) {
            this.attackAnimationTimer--;
        }
    }

    public boolean toggleForm() {
        if (this.transformCooldown > 0) {
            return false;
        }
        int newForm = isVehicleForm() ? FORM_ROBOT : FORM_VEHICLE;
        this.setForm(newForm);
        this.transformCooldown = 40;
        this.playTransformSound();
        this.triggerAnim(ANIM_CONTROLLER,
                newForm == FORM_VEHICLE ? "transform_to_vehicle" : "transform_to_robot");
        return true;
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hurt = super.doHurtTarget(target);
        if (hurt && !this.isVehicleForm()) {
            this.attackAnimationTimer = 14;
            this.triggerAnim(ANIM_CONTROLLER,
                    this.getRandom().nextBoolean() ? "attack_right" : "attack_left");
        }
        return hurt;
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand == InteractionHand.MAIN_HAND) {
            if (!this.level().isClientSide) {
                this.toggleForm();
            }
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        return super.mobInteract(player, hand);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Form", getForm());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setForm(tag.getInt("Form"));
    }

    private PlayState mainAnimation(AnimationState<RatchetEntity> state) {
        if (this.isVehicleForm() || this.attackAnimationTimer > 0) {
            return PlayState.STOP;
        }
        if (state.isMoving()) {
            state.setAndContinue(RawAnimation.begin().thenLoop("walk"));
        } else {
            state.setAndContinue(RawAnimation.begin().thenLoop("idle"));
        }
        return PlayState.CONTINUE;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        software.bernie.geckolib.animation.AnimationController<RatchetEntity> controller =
                new software.bernie.geckolib.animation.AnimationController<>(this, ANIM_CONTROLLER, 4, this::mainAnimation);
        controller.triggerableAnim("transform_to_vehicle",
                software.bernie.geckolib.animation.RawAnimation.begin().then("transform_to_vehicle",
                        software.bernie.geckolib.animation.Animation.LoopType.HOLD_ON_LAST_FRAME));
        controller.triggerableAnim("transform_to_robot",
                software.bernie.geckolib.animation.RawAnimation.begin().then("transform_to_robot",
                        software.bernie.geckolib.animation.Animation.LoopType.HOLD_ON_LAST_FRAME));
        controllers.add(controller);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }
}
