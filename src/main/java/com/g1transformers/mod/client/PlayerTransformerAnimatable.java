package com.g1transformers.mod.client;

import com.g1transformers.mod.TransformerCharacter;
import com.g1transformers.mod.TransformerData;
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
    private static final long TRANSFORM_TICKS = 24L;
    private static final long VEHICLE_SWITCH_TICKS = 14L;

    public boolean inDedicatedVehiclePhase() {
        if (!this.vehicle) {
            return false;
        }
        TransformerCharacter character = TransformerCharacter.byIndex(this.characterIndex);
        if (character != TransformerCharacter.OPTIMUS && character != TransformerCharacter.RATCHET
                && character != TransformerCharacter.STARSCREAM) {
            return false;
        }
        return getTick(null) >= this.forwardUntil - VEHICLE_SWITCH_TICKS;
    }

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final UUID playerId;
    private volatile int characterIndex;
    private volatile boolean vehicle;
    private volatile int weaponMode;
    private volatile int combatMode;
    private volatile long forwardUntil;
    private volatile long reverseUntil;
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

    public int combatMode() {
        return this.combatMode;
    }

    public void syncState(int characterIndex, boolean vehicle, int weaponMode, int combatMode) {
        if (this.characterIndex == characterIndex && this.vehicle == vehicle
                && this.weaponMode == weaponMode && this.combatMode == combatMode) {
            return;
        }
        TransformerCharacter old = TransformerCharacter.byIndex(this.characterIndex);
        TransformerCharacter next = TransformerCharacter.byIndex(characterIndex);
        int oldWeapon = this.weaponMode;
        boolean oldVehicle = this.vehicle;
        this.characterIndex = characterIndex;
        this.vehicle = vehicle;
        this.weaponMode = weaponMode;
        this.combatMode = combatMode;
        this.hasLastPos = false;
        if (old == next && next.isTransformer() && vehicle != oldVehicle) {
            double now = getTick(null);
            if (vehicle) {
                this.forwardUntil = (long) now + TRANSFORM_TICKS;
            } else {
                this.reverseUntil = (long) now + TRANSFORM_TICKS;
            }
        }
        if (old == next && next.isTransformer() && weaponMode != oldWeapon) {
            String ranged = next == TransformerCharacter.SOUNDWAVE ? "soundwave_shoot" : "robot_ranged_shoot";
            trigger(weaponMode == 1 ? "robot_melee_slash" : ranged);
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
        double now = getTick(null);
        if (this.vehicle) {
            if (character == TransformerCharacter.SOUNDWAVE) {
                if (now < this.forwardUntil) {
                    return state.setAndContinue(RawAnimation.begin()
                            .then("soundwave_to_vehicle", LoopType.PLAY_ONCE)
                            .thenLoop("soundwave_tape_idle"));
                }
                return state.setAndContinue(RawAnimation.begin().thenLoop("soundwave_tape_idle"));
            }
            if (inDedicatedVehiclePhase()) {
                String appear = switch (character) {
                    case OPTIMUS -> "truck_appear";
                    case RATCHET -> "van_appear";
                    default -> "jet_appear";
                };
                String drive = switch (character) {
                    case OPTIMUS -> "truck_drive";
                    case RATCHET -> "van_drive";
                    default -> "jet_fly";
                };
                if (now < this.forwardUntil) {
                    return state.setAndContinue(RawAnimation.begin()
                            .then(appear, LoopType.PLAY_ONCE)
                            .thenLoop(drive));
                }
                return state.setAndContinue(RawAnimation.begin().thenLoop(drive));
            }
            String loop = character == TransformerCharacter.STARSCREAM ? prefix + "_fly" : prefix + "_drive";
            if (now < this.forwardUntil) {
                return state.setAndContinue(RawAnimation.begin()
                        .then(prefix + "_to_vehicle", LoopType.PLAY_ONCE)
                        .thenLoop(loop));
            }
            return state.setAndContinue(RawAnimation.begin().thenLoop(loop));
        }
        if (now < this.reverseUntil) {
            return state.setAndContinue(RawAnimation.begin().then(prefix + "_to_robot", LoopType.PLAY_ONCE));
        }
        if (this.combatMode == TransformerData.COMBAT_RANGED) {
            return state.setAndContinue(RawAnimation.begin()
                    .thenLoop(state.isMoving() ? "robot_ranged_walk" : "robot_ranged_idle"));
        }
        if (this.combatMode == TransformerData.COMBAT_MELEE) {
            return state.setAndContinue(RawAnimation.begin()
                    .thenLoop(state.isMoving() ? "robot_melee_walk" : "robot_melee_idle"));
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
        controller.triggerableAnim("robot_melee_slash",
                RawAnimation.begin().then("robot_melee_slash", LoopType.PLAY_ONCE));
        controller.triggerableAnim("robot_ranged_shoot",
                RawAnimation.begin().then("robot_ranged_shoot", LoopType.PLAY_ONCE));
        controller.triggerableAnim("robot_punch_left",
                RawAnimation.begin().then("robot_punch_left", LoopType.PLAY_ONCE));
        controller.triggerableAnim("robot_punch_right",
                RawAnimation.begin().then("robot_punch_right", LoopType.PLAY_ONCE));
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
