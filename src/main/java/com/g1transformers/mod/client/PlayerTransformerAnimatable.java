package com.g1transformers.mod.client;

import com.g1transformers.mod.TransformerCharacter;
import net.minecraft.client.Minecraft;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.animation.PlayState;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.animation.Animation.LoopType;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class PlayerTransformerAnimatable implements GeoAnimatable {
    private static final Map<UUID, PlayerTransformerAnimatable> INSTANCES = new ConcurrentHashMap<>();
    public static final String CONTROLLER = "main";

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final UUID playerId;
    private volatile int characterIndex;
    private volatile boolean vehicle;
    private volatile int weaponMode;
    private double lastX;
    private double lastZ;
    private boolean hasLastPos;
    private double wheelAngle;

    private PlayerTransformerAnimatable(UUID playerId) {
        this.playerId = playerId;
    }

    public static PlayerTransformerAnimatable get(UUID playerId) {
        return INSTANCES.computeIfAbsent(playerId, PlayerTransformerAnimatable::new);
    }

    public boolean isVehicle() {
        return this.vehicle;
    }

    public int characterIndex() {
        return this.characterIndex;
    }

    public int weaponMode() {
        return this.weaponMode;
    }

    public void syncState(int characterIndex, boolean vehicle, int weaponMode) {
        if (this.characterIndex == characterIndex && this.vehicle == vehicle && this.weaponMode == weaponMode) {
            return;
        }
        TransformerCharacter old = TransformerCharacter.byIndex(this.characterIndex);
        TransformerCharacter next = TransformerCharacter.byIndex(characterIndex);
        int oldWeapon = this.weaponMode;
        this.characterIndex = characterIndex;
        this.vehicle = vehicle;
        this.weaponMode = weaponMode;
        this.hasLastPos = false;
        if (old == next && next.isTransformer()) {
            if (vehicle != this.vehicle) {
                trigger(next.animPrefix() + (vehicle ? "_to_vehicle" : "_to_robot"));
            } else if (weaponMode != oldWeapon) {
                trigger(weaponMode == 1 ? "robot_melee_slash" : "robot_ranged_shoot");
            }
        }
    }

    public void trigger(String animation) {
        this.cache.getManagerForId(0L).tryTriggerAnimation(CONTROLLER, animation);
    }

    public void updateWheelAngle(double x, double z) {
        if (this.hasLastPos) {
            double dx = x - this.lastX;
            double dz = z - this.lastZ;
            this.wheelAngle += Math.sqrt(dx * dx + dz * dz) / 7.85D;
        }
        this.lastX = x;
        this.lastZ = z;
        this.hasLastPos = true;
    }

    public double wheelAngle() {
        return this.wheelAngle;
    }

    private PlayState predicate(AnimationState<PlayerTransformerAnimatable> state) {
        TransformerCharacter character = TransformerCharacter.byIndex(this.characterIndex);
        if (!character.isTransformer()) {
            return PlayState.STOP;
        }
        String prefix = character.animPrefix();
        if (this.vehicle) {
            String loop = character == TransformerCharacter.STARSCREAM ? prefix + "_fly" : prefix + "_drive";
            return state.setAndContinue(RawAnimation.begin().thenLoop(loop));
        }
        if (state.isMoving()) {
            return state.setAndContinue(RawAnimation.begin().thenLoop("robot_walk"));
        }
        return state.setAndContinue(RawAnimation.begin().thenLoop("robot_idle"));
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        AnimationController<PlayerTransformerAnimatable> controller =
                new AnimationController<>(this, CONTROLLER, 4, this::predicate);
        for (TransformerCharacter character : TransformerCharacter.VALUES) {
            if (!character.isTransformer()) {
                continue;
            }
            String prefix = character.animPrefix();
            controller.triggerableAnim(prefix + "_to_vehicle",
                    RawAnimation.begin().then(prefix + "_to_vehicle", LoopType.HOLD_ON_LAST_FRAME));
            controller.triggerableAnim(prefix + "_to_robot",
                    RawAnimation.begin().then(prefix + "_to_robot", LoopType.HOLD_ON_LAST_FRAME));
        }
        controller.triggerableAnim("robot_melee_slash",
                RawAnimation.begin().then("robot_melee_slash", LoopType.PLAY_ONCE));
        controller.triggerableAnim("robot_ranged_shoot",
                RawAnimation.begin().then("robot_ranged_shoot", LoopType.PLAY_ONCE));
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
