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
        controllers.add(new AnimationController<>(this, RatchetEntity.ANIM_CONTROLLER, 4, this::predicate));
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
