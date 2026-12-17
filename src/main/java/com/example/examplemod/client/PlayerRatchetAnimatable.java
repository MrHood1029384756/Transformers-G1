package com.example.examplemod.client;

import com.example.examplemod.RatchetEntity;
import net.minecraft.client.Minecraft;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.animation.PlayState;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class PlayerRatchetAnimatable implements GeoAnimatable {
    private static final Map<UUID, PlayerRatchetAnimatable> INSTANCES = new ConcurrentHashMap<>();

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final UUID playerId;
    private volatile int currentForm;
    private volatile int lastSyncedForm;
    private volatile int combatStance;
    private volatile boolean axeActive;
    private volatile String transformerName = "ratchet";
    private volatile boolean trailerState;
    private float trailerYaw;
    private double wheelAngle;
    private double lastX;
    private double lastZ;
    private boolean hasLastPos;

    private PlayerRatchetAnimatable(UUID playerId) {
        this.playerId = playerId;
    }

    public static PlayerRatchetAnimatable get(UUID playerId) {
        return INSTANCES.computeIfAbsent(playerId, PlayerRatchetAnimatable::new);
    }

    public int currentForm() {
        return this.currentForm;
    }

    public int lastSyncedForm() {
        return this.lastSyncedForm;
    }

    public int combatStance() {
        return this.combatStance;
    }

    public boolean axeActive() {
        return this.axeActive;
    }

    public void updateForm(int form) {
        this.currentForm = form;
        this.lastSyncedForm = form;
        this.cache.getManagerForId(0L).tryTriggerAnimation(RatchetEntity.ANIM_CONTROLLER,
                form == 1 ? "transform_to_vehicle" : "transform_to_robot");
    }

    public void updateCombat(int stance, boolean axe) {
        this.combatStance = stance;
        this.axeActive = axe;
    }

    public void updateTransformer(String name) {
        if (!name.isEmpty() && !"ratchet".equals(name) && !"optimus_prime".equals(name)
                && !"megatron".equals(name) && !"soundwave".equals(name)) {
            name = "ratchet";
        }
        this.transformerName = name;
    }

    public String transformerName() {
        return this.transformerName;
    }

    public float trailerYaw() {
        return this.trailerYaw;
    }

    public double wheelAngle() {
        return this.wheelAngle;
    }

    public void updateTrailer(float bodyYaw, double x, double z) {
        if (this.hasLastPos) {
            double dx = x - this.lastX;
            double dz = z - this.lastZ;
            double dist = Math.sqrt(dx * dx + dz * dz);
            this.wheelAngle += dist * (16.0D / 7.0D);
        }
        this.lastX = x;
        this.lastZ = z;
        this.hasLastPos = true;
        float target = net.minecraft.util.Mth.wrapDegrees(bodyYaw - this.trailerYaw);
        this.trailerYaw = net.minecraft.util.Mth.wrapDegrees(this.trailerYaw + target * 0.08F);
    }

    public void resetTrailerTracking() {
        this.hasLastPos = false;
    }

    public void triggerAnim(String anim) {
        this.cache.getManagerForId(0L).tryTriggerAnimation(RatchetEntity.ANIM_CONTROLLER, anim);
    }

    private PlayState predicate(AnimationState<PlayerRatchetAnimatable> state) {
        if (this.currentForm == 1) {
            return PlayState.STOP;
        }
        if (this.combatStance == 1) {
            return state.setAndContinue(RawAnimation.begin().thenLoop("stance_melee"));
        }
        if (this.combatStance == 2) {
            return state.setAndContinue(RawAnimation.begin().thenLoop("stance_ranged"));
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
        software.bernie.geckolib.animation.AnimationController<PlayerRatchetAnimatable> controller =
                new AnimationController<>(this, RatchetEntity.ANIM_CONTROLLER, 4, this::predicate);
        controller.triggerableAnim("attack_left",
                RawAnimation.begin().then("attack_left", software.bernie.geckolib.animation.Animation.LoopType.PLAY_ONCE));
        controller.triggerableAnim("attack_right",
                RawAnimation.begin().then("attack_right", software.bernie.geckolib.animation.Animation.LoopType.PLAY_ONCE));
        controller.triggerableAnim("shoot",
                RawAnimation.begin().then("shoot", software.bernie.geckolib.animation.Animation.LoopType.PLAY_ONCE));
        controller.triggerableAnim("transform_to_vehicle",
                RawAnimation.begin().then("transform_to_vehicle", software.bernie.geckolib.animation.Animation.LoopType.HOLD_ON_LAST_FRAME));
        controller.triggerableAnim("transform_to_robot",
                RawAnimation.begin().then("transform_to_robot", software.bernie.geckolib.animation.Animation.LoopType.HOLD_ON_LAST_FRAME));
        controllers.add(controller);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }

    @Override
    public double getTick(Object o) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null) {
            var player = mc.level.getPlayerByUUID(this.playerId);
            if (player != null) {
                return player.tickCount;
            }
            return mc.level.getGameTime();
        }
        return 0.0D;
    }
}
