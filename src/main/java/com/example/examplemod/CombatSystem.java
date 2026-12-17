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
    public static final float LASER_COST_MIN = 2.5F;
    public static final float LASER_COST_MAX = 5.0F;
    public static final int GUN_STUN_TICKS = 40;
    public static final int DISARM_PICKUP_DELAY = 30;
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
                if (state.form() == 1 || stance != CombatStance.MELEE
                        || !TransformerRegistry.hasTwoHandedWeapon(transformer)) {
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
        TransformerActionHandler.writeCombatToArmor(player, stance, axeActive);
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
        if (!state.ratchetEquipped() || state.form() == 1 || state.combatStance() == CombatStance.NONE) {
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
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        if (button == 1 && TransformerRegistry.hasTwoHandedWeapon(transformer) && state.axeActive()) {
            axeStrike(player);
        } else {
            meleeStrike(player, button == 0 ? "attack_left" : "attack_right", MELEE_DAMAGE, MELEE_KNOCKBACK,
                    ParticleTypes.CRIT);
        }
    }

    private static void meleeStrike(Player player, String anim, float damage, double knockback,
                                    net.minecraft.core.particles.SimpleParticleType hitParticle) {
        broadcastAnim(player, anim);
        Vec3 look = player.getLookAngle();
        Vec3 center = player.getEyePosition().add(look.scale(1.6D));
        AABB box = new AABB(center, center).inflate(1.8D, 1.4D, 1.8D);
        List<LivingEntity> targets = player.level().getEntitiesOfClass(LivingEntity.class, box,
                e -> e.isAlive() && e != player && !(e instanceof RatchetEntity));
        for (LivingEntity target : targets) {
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
        float cost = LASER_COST_MIN + player.getRandom().nextFloat() * (LASER_COST_MAX - LASER_COST_MIN);
        if (state.energon() < cost) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.no_energon"), true);
            return;
        }
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withEnergon(state.energon() - cost));
        TransformerActionHandler.syncEnergon(player);
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        boolean blue = TransformerRegistry.isAutobot(transformer);
        LaserBoltEntity bolt = new LaserBoltEntity(player.level(), player, blue);
        Vec3 look = player.getLookAngle();
        Vec3 right = new Vec3(-look.z, 0.0D, look.x).normalize();
        Vec3 muzzle = player.getEyePosition().add(look.scale(1.3D)).add(0.0D, -0.1D, 0.0D).add(right.scale(0.25D));
        bolt.setPos(muzzle.x, muzzle.y, muzzle.z);
        bolt.shoot(look.x, look.y + 0.02D, look.z, 1.8F, 0.5F);
        player.level().addFreshEntity(bolt);
        bolt.playShootSound();
        broadcastAnim(player, "shoot");
    }

    private static void broadcastAnim(Player player, String anim) {
        if (player instanceof ServerPlayer serverPlayer) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(serverPlayer,
                    new ModAttachmentsAndNetwork.PlayerCombatAnimPayload(serverPlayer.getUUID(), anim));
        }
    }

    public static void tickCooldown(Player player) {
        if (player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (state.abilityCooldown() > 0) {
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                    state.withCooldown(state.abilityCooldown() - 1));
        }
    }

    private static boolean blocksWorld(Player player) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        return state.ratchetEquipped()
                && state.form() == 0
                && state.combatStance() != CombatStance.NONE;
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
        }
    }

    public static void onEntityInteract(PlayerInteractEvent.EntityInteract event) {
        if (blocksWorld(event.getEntity())) {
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
