package com.example.examplemod;

import com.example.examplemod.client.PlayerRatchetAnimatable;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.item.ItemTossEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.List;

public final class CombatSystem {
    public static final float MELEE_DAMAGE = 11.0F;
    public static final float AXE_DAMAGE = 18.0F;
    public static final float MELEE_KNOCKBACK = 0.55F;
    public static final float AXE_KNOCKBACK = 0.9F;
    public static final float LASER_COST_MIN = 0.5F;
    public static final float LASER_COST_MAX = 1.0F;
    public static final float LASER_DAMAGE_ION = 14.0F;
    public static final int GUN_STUN_TICKS = 40;
    public static final int VOLLEY_COOLDOWN_TICKS = 80;
    public static final float VOLLEY_DAMAGE = 22.0F;
    public static final int DISARM_PICKUP_DELAY = 30;
    public static final float MELEE_RANGE = 4.0F;
    public static final float HAND_ZONE_MIN_HEIGHT = 0.55F;
    public static final float HAND_ZONE_MAX_HEIGHT = 0.85F;
    public static final float HAND_ZONE_MIN_SIDE = 0.25F;

    private CombatSystem() {
    }

    public static void handleStanceKeyOnServer(ModAttachmentsAndNetwork.StancePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> applyStanceKey(context.player(), payload.key()));
    }

    public static void handleCombatActionOnServer(ModAttachmentsAndNetwork.CombatActionPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> applyCombatAction(context.player(), payload.button()));
    }

    public static void handleCombatAnimOnClient(ModAttachmentsAndNetwork.PlayerCombatAnimPayload payload, IPayloadContext context) {
        context.enqueueWork(() ->
                PlayerRatchetAnimatable.get(payload.player()).triggerAnim(payload.anim()));
    }

    private static void applyStanceKey(Player player, int key) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped()) {
            return;
        }
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        CombatStance stance = state.combatStance();
        switch (key) {
            case 0 -> {
                if (state.form() == 1) {
                    return;
                }
                setCombat(player, state, stance == CombatStance.MELEE ? CombatStance.NONE : CombatStance.MELEE,
                        state.axeActive());
            }
            case 1 -> {
                if (state.form() == 1) {
                    if (TransformerRegistry.isMegatron(transformer)) {
                        setCombat(player, state, stance == CombatStance.RANGED ? CombatStance.NONE : CombatStance.RANGED,
                                false);
                    }
                    return;
                }
                if (stance == CombatStance.RANGED) {
                    setCombat(player, state, CombatStance.NONE, false);
                    return;
                }
                if (TransformerRegistry.hasBlaster(transformer)
                        && !moveBlasterToHand(player, TransformerRegistry.blasterFor(transformer))) {
                    player.displayClientMessage(
                            Component.translatable("message.transformers_g1.weapon_knocked"), true);
                    return;
                }
                setCombat(player, state, CombatStance.RANGED, false);
            }
            case 2 -> {
                if (state.form() == 1) {
                    if (TransformerRegistry.isSoundwave(transformer)) {
                        TransformerActionHandler.toggleMusic(player);
                        return;
                    }
                    if (TransformerRegistry.isOptimus(transformer)) {
                        boolean attached = !state.hasTrailer();
                        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withTrailer(attached));
                        TransformerActionHandler.writeCombatToArmor(player);
                        TransformerActionHandler.syncEnergon(player);
                        if (attached) {
                            VehicleSeats.spawnTrailerSeats(player);
                        } else {
                            VehicleSeats.removeTrailerSeats(player);
                        }
                        player.displayClientMessage(Component.translatable(attached
                                ? "message.transformers_g1.trailer_attached"
                                : "message.transformers_g1.trailer_detached"), true);
                    }
                    return;
                }
                if ("ratchet".equals(transformer)) {
                    TransformerActionHandler.toggleMedStation(player);
                    return;
                }
                if (TransformerRegistry.isSoundwave(transformer)) {
                    sonicWave(player, state);
                    return;
                }
                if (TransformerRegistry.isMegatron(transformer)) {
                    chargedVolley(player, state);
                    return;
                }
                if (stance != CombatStance.MELEE || !TransformerRegistry.hasTwoHandedWeapon(transformer)) {
                    return;
                }
                setCombat(player, state, CombatStance.MELEE, !state.axeActive());
            }
            default -> {
            }
        }
    }

    private static void setCombat(Player player, ModAttachmentsAndNetwork.TransformerState state,
                                  CombatStance stance, boolean axeActive) {
        ModAttachmentsAndNetwork.TransformerState updated =
                state.withCombat(stance, axeActive);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, updated);
        TransformerActionHandler.writeCombatToArmor(player);
        TransformerActionHandler.syncEnergon(player);
    }

    private static boolean moveBlasterToHand(Player player, Item blaster) {
        Inventory inventory = player.getInventory();
        int found = -1;
        for (int i = 0; i < inventory.items.size(); i++) {
            if (inventory.items.get(i).is(blaster)) {
                found = i;
                break;
            }
        }
        if (found < 0) {
            return false;
        }
        if (found != inventory.selected) {
            ItemStack blasterStack = inventory.items.get(found);
            ItemStack current = inventory.getSelected();
            inventory.items.set(found, current);
            inventory.items.set(inventory.selected, blasterStack);
        }
        return true;
    }

    private static void applyCombatAction(Player player, int button) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped() || state.combatStance() == CombatStance.NONE) {
            return;
        }
        String transformerName = TransformerRegistry.byIndex(state.transformerIndex()).name();
        if (state.form() == 1 && !TransformerRegistry.isMegatron(transformerName)) {
            return;
        }
        if (state.combatStance() == CombatStance.RANGED) {
            if (state.abilityCooldown() > 0) {
                player.displayClientMessage(
                        Component.translatable("message.transformers_g1.gun_reloading"), true);
                return;
            }
            fireLaser(player, state);
            return;
        }
        if (button == 1 && TransformerRegistry.hasTwoHandedWeapon(transformerName) && state.axeActive()) {
            axeStrike(player);
        } else {
            meleeStrike(player, button == 0 ? "attack_left" : "attack_right",
                    TransformerRegistry.meleeDamage(transformerName), MELEE_KNOCKBACK,
                    ParticleTypes.CRIT);
        }
    }

    private static void meleeStrike(Player player, String anim, float damage, double knockback,
                                    net.minecraft.core.particles.SimpleParticleType hitParticle) {
        broadcastAnim(player, anim);
        Vec3 look = player.getLookAngle();
        Vec3 eye = player.getEyePosition();
        AABB box = player.getBoundingBox().inflate(MELEE_RANGE, 2.0D, MELEE_RANGE);
        List<LivingEntity> targets = player.level().getEntitiesOfClass(LivingEntity.class, box,
                e -> e.isAlive() && e != player && !(e instanceof RatchetEntity));
        for (LivingEntity target : targets) {
            Vec3 toTarget = target.getBoundingBox().getCenter().subtract(eye);
            if (toTarget.length() > MELEE_RANGE) {
                continue;
            }
            Vec3 flatLook = new Vec3(look.x, 0.0D, look.z).normalize();
            Vec3 flatTarget = new Vec3(toTarget.x, 0.0D, toTarget.z);
            if (flatTarget.lengthSqr() > 1.0E-4D
                    && flatTarget.normalize().dot(flatLook) < -0.1D) {
                continue;
            }
            if (target.hurt(player.damageSources().playerAttack(player), damage)) {
                target.knockback(knockback, player.getX() - target.getX(), player.getZ() - target.getZ());
                if (player.level() instanceof ServerLevel serverLevel) {
                    serverLevel.sendParticles(hitParticle,
                            target.getX(), target.getY() + target.getBbHeight() * 0.5D, target.getZ(),
                            8, 0.2D, 0.2D, 0.2D, 0.1D);
                }
            }
        }
        player.level().playSound(null, player.blockPosition(),
                SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1.0F, 0.9F);
    }

    private static void axeStrike(Player player) {
        meleeStrike(player, "attack_right", AXE_DAMAGE, AXE_KNOCKBACK, ParticleTypes.FLAME);
        if (player.level() instanceof ServerLevel serverLevel) {
            Vec3 look = player.getLookAngle();
            Vec3 center = player.getEyePosition().add(look.scale(2.0D));
            serverLevel.sendParticles(ParticleTypes.LARGE_SMOKE,
                    center.x, center.y, center.z, 12, 1.0D, 0.6D, 1.0D, 0.02D);
        }
        player.level().playSound(null, player.blockPosition(),
                SoundEvents.FIRECHARGE_USE, SoundSource.PLAYERS, 1.0F, 0.8F);
    }

    private static void fireLaser(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        boolean ionBlaster = player.getMainHandItem().is(TransformerRegistry.ION_BLASTER.get());
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        float cost = ionBlaster ? 1.0F : (TransformerRegistry.isMegatron(transformer) ? 0.6F : LASER_COST_MIN);
        float damage = ionBlaster ? LASER_DAMAGE_ION : LaserBoltEntity.LASER_DAMAGE;
        if (state.energon() < cost) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.no_energon"), true);
            return;
        }
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withEnergon(state.energon() - cost));
        TransformerActionHandler.syncEnergon(player);
        boolean blue = TransformerRegistry.isAutobot(transformer);
        LaserBoltEntity bolt = new LaserBoltEntity(player.level(), player, blue, damage);
        Vec3 look = player.getLookAngle();
        Vec3 muzzle;
        if (state.form() == 1) {
            Vec3 turretBase = player.position().add(0.0D, 1.7D, 0.0D);
            muzzle = turretBase.add(look.scale(3.2D));
            if (muzzle.y < turretBase.y + 0.2D) {
                muzzle = new Vec3(turretBase.x + look.x * 1.5D, turretBase.y + 0.2D,
                        turretBase.z + look.z * 1.5D);
            }
            bolt.shoot(look.x, look.y, look.z, 1.8F, 0.05F);
            bolt.setPos(muzzle.x, muzzle.y, muzzle.z);
            player.level().addFreshEntity(bolt);
            bolt.playShootSound();
            broadcastAnim(player, "shoot");
            return;
        }
        Vec3 right = new Vec3(-look.z, 0.0D, look.x).normalize();
        double sideOffset = TransformerRegistry.isMegatron(transformer) ? 0.45D : 0.25D;
        muzzle = player.getEyePosition().add(look.scale(1.3D)).add(0.0D, -0.1D, 0.0D).add(right.scale(sideOffset));
        bolt.setPos(muzzle.x, muzzle.y, muzzle.z);
        bolt.shoot(look.x, look.y + 0.02D, look.z, 1.8F, 0.3F);
        player.level().addFreshEntity(bolt);
        bolt.playShootSound();
        broadcastAnim(player, "shoot");
    }

    public static final int SONIC_WAVE_COOLDOWN_TICKS = 70;
    public static final float SONIC_WAVE_COST = 1.2F;
    public static final float SONIC_WAVE_DAMAGE = 8.0F;
    public static final double SONIC_WAVE_RADIUS = 7.0D;

    private static void sonicWave(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        if (state.abilityCooldown() > 0) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.gun_reloading"), true);
            return;
        }
        if (state.energon() < SONIC_WAVE_COST) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.no_energon"), true);
            return;
        }
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withEnergon(state.energon() - SONIC_WAVE_COST).withCooldown(SONIC_WAVE_COOLDOWN_TICKS));
        TransformerActionHandler.syncEnergon(player);
        player.level().playSound(null, player.blockPosition(),
                SoundEvents.WARDEN_SONIC_BOOM, SoundSource.PLAYERS, 1.2F, 1.0F);
        if (player.level() instanceof ServerLevel serverLevel) {
            Vec3 eye = player.getEyePosition();
            serverLevel.sendParticles(ParticleTypes.SONIC_BOOM,
                    eye.x, eye.y, eye.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
            serverLevel.sendParticles(ParticleTypes.SONIC_BOOM,
                    eye.x, eye.y, eye.z, 6, 2.5D, 1.0D, 2.5D, 0.0D);
            for (LivingEntity target : serverLevel.getEntitiesOfClass(LivingEntity.class,
                    player.getBoundingBox().inflate(SONIC_WAVE_RADIUS),
                    e -> e.isAlive() && e != player && !(e instanceof RatchetEntity) && e.getVehicle() != player)) {
                Vec3 dir = target.position().subtract(player.position());
                Vec3 push = (dir.lengthSqr() < 1.0E-4D ? new Vec3(0, 1, 0) : dir.normalize())
                        .scale(0.9D).add(0.0D, 0.4D, 0.0D);
                target.push(push.x, push.y, push.z);
                target.hurt(player.damageSources().playerAttack(player), SONIC_WAVE_DAMAGE);
                target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 60, 3));
                target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.WEAKNESS, 60, 1));
            }
        }
    }

    private static void chargedVolley(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        if (state.abilityCooldown() > 0) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.gun_reloading"), true);
            return;
        }
        float cost = 2.0F;
        if (state.energon() < cost) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.no_energon"), true);
            return;
        }
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withEnergon(state.energon() - cost).withCooldown(VOLLEY_COOLDOWN_TICKS));
        TransformerActionHandler.syncEnergon(player);
        boolean blue = TransformerRegistry.isAutobot(TransformerRegistry.byIndex(state.transformerIndex()).name());
        LaserBoltEntity bolt = new LaserBoltEntity(player.level(), player, blue, VOLLEY_DAMAGE, true);
        Vec3 look = player.getLookAngle();
        Vec3 muzzle = player.getEyePosition().add(look.scale(1.5D)).add(0.0D, -0.2D, 0.0D);
        bolt.setPos(muzzle.x, muzzle.y, muzzle.z);
        bolt.shoot(look.x, look.y + 0.02D, look.z, 1.6F, 0.3F);
        player.level().addFreshEntity(bolt);
        bolt.playShootSound();
        player.level().playSound(null, player.blockPosition(),
                SoundEvents.FIRECHARGE_USE, SoundSource.PLAYERS, 1.2F, 0.7F);
        broadcastAnim(player, "shoot");
    }

    private static void broadcastAnim(Player player, String anim) {
        if (player instanceof ServerPlayer serverPlayer) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(serverPlayer,
                    new ModAttachmentsAndNetwork.PlayerCombatAnimPayload(serverPlayer.getUUID(), anim));
        }
    }

    public static void tickPlayer(Player player) {
        if (player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (state.abilityCooldown() > 0) {
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                    state.withCooldown(state.abilityCooldown() - 1));
        }
        applyAttributes(player, state);
        vehicleRam(player, state);
        vehicleSteam(player, state);
        giantFootsteps(player, state);
        energonStarvation(player);
        DamageDecalSystem.tick(player);
    }

    private static void energonStarvation(Player player) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped() || state.energon() > 0.0F) {
            return;
        }
        if (player.isCreative() || player.isSpectator() || player.getAbilities().invulnerable) {
            return;
        }
        if (player.tickCount % 40 == 0) {
            player.hurt(player.level().damageSources().starve(), 2.0F);
            player.displayClientMessage(
                    Component.translatable("message.transformers_g1.energon_starving"), true);
        }
    }

    private static final java.util.Map<java.util.UUID, Vec3> STEP_TRACKER = new java.util.HashMap<>();

    private static void giantFootsteps(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        if (!state.ratchetEquipped() || state.form() != 0 || !player.onGround()) {
            return;
        }
        Vec3 pos = player.position();
        Vec3 last = STEP_TRACKER.get(player.getUUID());
        if (last == null) {
            STEP_TRACKER.put(player.getUUID(), pos);
            return;
        }
        if (last.subtract(pos).horizontalDistance() >= 2.2D) {
            STEP_TRACKER.put(player.getUUID(), pos);
            player.level().playSound(null, player.blockPosition(),
                    SoundEvents.IRON_GOLEM_STEP, net.minecraft.sounds.SoundSource.PLAYERS, 0.9F, 0.55F);
        }
    }

    private static void vehicleSteam(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        if (!state.ratchetEquipped() || state.form() != 1
                || player.getDeltaMovement().horizontalDistance() < 0.08D
                || player.level().getGameTime() % 15L != 0L
                || !(player.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        Vec3 back = player.position().subtract(player.getLookAngle().scale(player.getBbWidth()));
        serverLevel.sendParticles(net.minecraft.core.particles.ParticleTypes.CAMPFIRE_COSY_SMOKE,
                back.x, player.getY() + player.getBbHeight() * 0.8D, back.z, 1, 0.05D, 0.05D, 0.05D, 0.005D);
    }

    public static final float RAM_DAMAGE = 7.0F;
    private static final java.util.Map<java.util.UUID, Long> RAM_COOLDOWN = new java.util.HashMap<>();

    private static void vehicleRam(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        if (!state.ratchetEquipped() || state.form() != 1) {
            return;
        }
        double speed = player.getDeltaMovement().horizontalDistance();
        if (speed < 0.28D) {
            return;
        }
        long now = player.level().getGameTime();
        Vec3 look = player.getLookAngle();
        Vec3 push = new Vec3(look.x, 0.0D, look.z);
        if (push.lengthSqr() < 1.0E-4D) {
            return;
        }
        push = push.normalize();
        for (Entity entity : player.level().getEntities(player, player.getBoundingBox().inflate(0.9D),
                e -> e instanceof LivingEntity living && living.isAlive()
                        && e.getVehicle() != player && !e.isPassengerOfSameVehicle(player))) {
            LivingEntity target = (LivingEntity) entity;
            Long until = RAM_COOLDOWN.get(target.getUUID());
            if (until != null && now < until) {
                continue;
            }
            Vec3 to = target.position().subtract(player.position());
            if (to.horizontalDistanceSqr() > 1.0E-4D && to.normalize().dot(push) < 0.05D) {
                continue;
            }
            RAM_COOLDOWN.put(target.getUUID(), now + 15L);
            target.hurt(player.damageSources().playerAttack(player), RAM_DAMAGE);
            target.push(push.x * 1.7D, 0.5D, push.z * 1.7D);
            target.hurtMarked = true;
            if (target instanceof Player tp && tp.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()) {
                tp.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 40, 2));
                tp.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.WEAKNESS, 40, 1));
            }
            player.level().playSound(null, target.blockPosition(),
                    net.minecraft.sounds.SoundEvents.PLAYER_ATTACK_KNOCKBACK,
                    net.minecraft.sounds.SoundSource.PLAYERS, 0.9F, 0.6F);
        }
    }

    private static final net.minecraft.resources.ResourceLocation STEP_MODIFIER = rl("step_height");
    private static final net.minecraft.resources.ResourceLocation SPEED_MODIFIER = rl("vehicle_speed");

    private static void applyAttributes(Player player, ModAttachmentsAndNetwork.TransformerState state) {
        if (!state.ratchetEquipped()) {
            removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.STEP_HEIGHT, STEP_MODIFIER);
            removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED, SPEED_MODIFIER);
            return;
        }
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        int form = state.form();
        double step = TransformerRegistry.stepHeight(transformer, form) - 0.6D;
        setModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.STEP_HEIGHT,
                STEP_MODIFIER, step, net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_VALUE);
        double speed = TransformerRegistry.speedMultiplier(transformer, form, state.hasTrailer()) - 1.0D;
        setModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED,
                SPEED_MODIFIER, speed,
                net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }

    private static void setModifier(Player player, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                    net.minecraft.resources.ResourceLocation id, double amount,
                                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation operation) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        if (instance.getModifier(id) instanceof net.minecraft.world.entity.ai.attributes.AttributeModifier existing
                && existing.amount() == amount) {
            return;
        }
        instance.removeModifier(id);
        if (amount != 0.0D) {
            instance.addTransientModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id, amount, operation));
        }
    }

    private static void removeModifier(Player player,
                                       net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                       net.minecraft.resources.ResourceLocation id) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance instance = player.getAttribute(attribute);
        if (instance != null) {
            instance.removeModifier(id);
        }
    }

    public static void onEntitySize(net.neoforged.neoforge.event.entity.EntityEvent.Size event) {
        if (!(event.getEntity() instanceof Player player) || !player.isAddedToLevel()) {
            return;
        }
        String transformer;
        int form;
        if (player.level().isClientSide) {
            ItemStack chest = player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST);
            if (!(chest.getItem() instanceof RatchetArmorItem)) {
                return;
            }
            net.minecraft.nbt.CompoundTag tag = chest.getOrDefault(
                    net.minecraft.core.component.DataComponents.CUSTOM_DATA,
                    net.minecraft.world.item.component.CustomData.EMPTY).copyTag();
            transformer = tag.getString("Transformer");
            form = tag.getInt("Form");
        } else {
            ModAttachmentsAndNetwork.TransformerState state =
                    player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            if (!state.ratchetEquipped()) {
                return;
            }
            transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
            form = state.form();
        }
        if (!TransformerRegistry.isKnownTransformer(transformer)) {
            return;
        }
        event.setNewSize(net.minecraft.world.entity.EntityDimensions.scalable(
                        TransformerRegistry.playerWidth(transformer, form),
                        TransformerRegistry.playerHeight(transformer, form))
                .withEyeHeight(TransformerRegistry.playerEyeHeight(transformer, form)));
    }

    public static void onEntityJoinLevel(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || !(event.getEntity() instanceof Player player)) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (state.ratchetEquipped()) {
            player.refreshDimensions();
        }
    }

    public static void onJump(net.neoforged.neoforge.event.entity.living.LivingEvent.LivingJumpEvent event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped() || state.form() != 0) {
            return;
        }
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        if (state.form() != 0) {
            return;
        }
        Vec3 movement = player.getDeltaMovement();
        player.setDeltaMovement(movement.x, TransformerRegistry.jumpVelocity(transformer), movement.z);
    }

    public static void onFall(net.neoforged.neoforge.event.entity.living.LivingFallEvent event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped() || state.form() != 0) {
            return;
        }
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        float tolerance = TransformerRegistry.fallTolerance(transformer);
        if (event.getDistance() <= tolerance) {
            event.setDamageMultiplier(0.0F);
        } else {
            event.setDamageMultiplier(1.0F - tolerance / event.getDistance());
        }
    }

    private static boolean holdingBlaster(Player player) {
        return player.getMainHandItem().getItem() instanceof BlasterItem
                || player.getOffhandItem().getItem() instanceof BlasterItem;
    }

    private static net.minecraft.resources.ResourceLocation rl(String path) {
        return net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }

    private static boolean blocksWorld(Player player) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped()) {
            return false;
        }
        if (state.form() == 0) {
            return state.combatStance() != CombatStance.NONE;
        }
        return state.form() == 1
                && state.combatStance() == CombatStance.RANGED
                && TransformerRegistry.isMegatron(
                        TransformerRegistry.byIndex(state.transformerIndex()).name());
    }

    public static void onBlockBreak(BlockEvent.BreakEvent event) {
        if (blocksWorld(event.getPlayer())) {
            event.setCanceled(true);
        }
    }

    public static void onLeftClickBlock(PlayerInteractEvent.LeftClickBlock event) {
        if (blocksWorld(event.getEntity())) {
            event.setCanceled(true);
        }
    }

    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        if (blocksWorld(event.getEntity())) {
            event.setCanceled(true);
            return;
        }
        if (holdingBlaster(event.getEntity())
                && event.getLevel().getBlockEntity(event.getPos()) instanceof net.minecraft.world.Container) {
            event.setCanceled(true);
        }
    }

    public static void onEntityInteract(PlayerInteractEvent.EntityInteract event) {
        if (!event.getLevel().isClientSide
                && event.getItemStack().getItem() instanceof EnergonSolderingIronItem
                && event.getTarget() instanceof Player target
                && target.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()) {
            DamageDecalSystem.repairBurns(event.getEntity(), target);
            event.setCanceled(true);
            return;
        }
        if (blocksWorld(event.getEntity())) {
            event.setCanceled(true);
            return;
        }
        if (event.getTarget() instanceof Player vehicle
                && !event.getLevel().isClientSide
                && vehicle.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()
                && vehicle.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).form() == 1) {
            String vehicleTransformer = TransformerRegistry.byIndex(
                    vehicle.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).transformerIndex()).name();
            Player clicker = event.getEntity();
            if (TransformerRegistry.isSoundwave(vehicleTransformer)) {
                if (vehicle.isPassenger() && vehicle.getVehicle() == clicker) {
                    vehicle.stopRiding();
                    vehicle.displayClientMessage(
                            Component.translatable("message.transformers_g1.soundwave_placed"), true);
                    clicker.displayClientMessage(
                            Component.translatable("message.transformers_g1.soundwave_placed"), true);
                } else if (!vehicle.isPassenger() && clicker != vehicle && !clicker.isPassenger()
                        && clicker.getMainHandItem().isEmpty()) {
                    boolean mounted = vehicle.startRiding(clicker, true);
                    if (mounted) {
                        vehicle.displayClientMessage(
                                Component.translatable("message.transformers_g1.soundwave_picked"), true);
                        clicker.displayClientMessage(
                                Component.translatable("message.transformers_g1.soundwave_picked"), true);
                        event.getLevel().playSound(null, vehicle.blockPosition(),
                                SoundEvents.METAL_PRESSURE_PLATE_CLICK_ON, SoundSource.PLAYERS, 0.6F, 1.2F);
                    }
                }
                event.setCanceled(true);
                return;
            }
            VehicleSeats.handleBoarding(clicker, vehicle);
            event.setCanceled(true);
        }
    }

    public static void onItemToss(ItemTossEvent event) {
        if (event.getEntity().getItem().getItem() instanceof BlasterItem) {
            event.setCanceled(true);
        }
    }

    public static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped() || state.combatStance() != CombatStance.RANGED) {
            return;
        }
        Entity source = event.getSource().getDirectEntity();
        Vec3 hitPoint;
        if (source instanceof Projectile projectile) {
            hitPoint = projectile.position();
        } else if (source instanceof LivingEntity attacker) {
            hitPoint = attacker.getEyePosition();
        } else {
            return;
        }
        Vec3 relative = hitPoint.subtract(player.position());
        float heightFraction = (float) (relative.y / player.getBbHeight());
        if (heightFraction < HAND_ZONE_MIN_HEIGHT || heightFraction > HAND_ZONE_MAX_HEIGHT) {
            return;
        }
        float yaw = player.yBodyRot * ((float) Math.PI / 180F);
        Vec3 right = new Vec3(-Math.cos(yaw), 0.0D, -Math.sin(yaw));
        double side = relative.x * right.x + relative.z * right.z;
        if (side < HAND_ZONE_MIN_SIDE) {
            return;
        }
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        if (TransformerRegistry.hasBuiltInGun(transformer)) {
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withCooldown(GUN_STUN_TICKS));
            TransformerActionHandler.syncEnergon(player);
            sparks(player);
            player.displayClientMessage(Component.translatable("message.transformers_g1.gun_jammed"), true);
            return;
        }
        Item blaster = TransformerRegistry.blasterFor(transformer);
        if (blaster == null) {
            return;
        }
        Inventory inventory = player.getInventory();
        boolean dropped = false;
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            if (inventory.getItem(i).is(blaster)) {
                inventory.setItem(i, ItemStack.EMPTY);
                dropped = true;
                break;
            }
        }
        if (dropped) {
            float pyaw = player.yBodyRot * ((float) Math.PI / 180F);
            Vec3 handRight = new Vec3(-Math.cos(pyaw), 0.0D, -Math.sin(pyaw));
            ItemEntity drop = new ItemEntity(player.level(),
                    player.getX() + handRight.x * 0.5D,
                    player.getY() + player.getBbHeight() * 0.7D,
                    player.getZ() + handRight.z * 0.5D,
                    new ItemStack(blaster));
            drop.setPickUpDelay(DISARM_PICKUP_DELAY);
            drop.setDeltaMovement(handRight.scale(0.4D).add(0.0D, 0.25D, 0.0D));
            player.level().addFreshEntity(drop);
        }
        setCombat(player, state, CombatStance.NONE, false);
        sparks(player);
        player.displayClientMessage(Component.translatable("message.transformers_g1.weapon_knocked"), true);
    }

    private static void sparks(Player player) {
        if (player.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                    player.getX(), player.getY() + player.getBbHeight() * 0.7D, player.getZ(),
                    20, 0.3D, 0.4D, 0.3D, 0.1D);
        }
        player.level().playSound(null, player.blockPosition(),
                SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 0.6F, 1.4F);
    }
}
