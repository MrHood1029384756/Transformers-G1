package com.example.examplemod;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class DamageDecalSystem {
    public static final int MAX_LEVEL = 3;
    public static final int HEAD = 0;
    public static final int TORSO = 1;
    public static final int RIGHT_ARM = 2;
    public static final int LEFT_ARM = 3;
    public static final int RIGHT_LEG = 4;
    public static final int LEFT_LEG = 5;

    private static final long DENT_HEAL_DELAY_TICKS = 900L;
    private static final long DENT_HEAL_INTERVAL_TICKS = 300L;
    private static final int REPAIR_IRON_COST = 3;

    private static final Map<UUID, Long> LAST_HURT = new ConcurrentHashMap<>();
    private static final Map<UUID, Long> DENT_HEAL_TIMER = new ConcurrentHashMap<>();

    private DamageDecalSystem() {
    }

    public static int[] levels(Player player) {
        ModAttachmentsAndNetwork.DamageState state = player.getData(ModAttachmentsAndNetwork.DAMAGE_STATE);
        int[] result = new int[12];
        for (int i = 0; i < 12; i++) {
            result[i] = state.level(i);
        }
        return result;
    }

    public static int sumRange(int[] lv, int from, int to) {
        int sum = 0;
        for (int i = from; i <= to; i++) {
            sum += lv[i];
        }
        return sum;
    }

    public static void onDamageApplied(LivingDamageEvent.Post event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped()) {
            return;
        }
        LAST_HURT.put(player.getUUID(), player.level().getGameTime());
        DamageSource source = event.getSource();
        boolean burn = isEnergyHit(source);
        if (source.is(DamageTypes.FALL)) {
            int level = event.getNewDamage() >= 12.0F ? 2 : 1;
            addDamage(player, RIGHT_LEG, false, level);
            addDamage(player, LEFT_LEG, false, level);
            return;
        }
        if (source.is(net.minecraft.tags.DamageTypeTags.IS_EXPLOSION)) {
            addDamage(player, TORSO, false, 1);
            addDamage(player, player.getRandom().nextBoolean() ? RIGHT_LEG : LEFT_LEG, false, 1);
            return;
        }
        int part = partForHit(player, source.getSourcePosition());
        addDamage(player, part, burn, event.getNewDamage() >= 10.0F ? 2 : 1);
    }

    public static void addRicochetDent(Player player, DamageSource source) {
        if (!player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()) {
            return;
        }
        LAST_HURT.put(player.getUUID(), player.level().getGameTime());
        addDamage(player, partForHit(player, source.getSourcePosition()), false, 1);
    }

    private static boolean isEnergyHit(DamageSource source) {
        if (source.getDirectEntity() instanceof LaserBoltEntity) {
            return true;
        }
        if (source.is(net.minecraft.tags.DamageTypeTags.IS_FIRE) || source.is(DamageTypes.LIGHTNING_BOLT)) {
            return true;
        }
        Entity direct = source.getDirectEntity();
        if (direct != null && direct.getType().is(TransformerRegistry.CYBERTRONIAN_PROJECTILE_TAG)) {
            return true;
        }
        return holdsEnergyWeapon(source.getEntity());
    }

    private static boolean holdsEnergyWeapon(Entity attacker) {
        if (!(attacker instanceof LivingEntity living)) {
            return false;
        }
        ItemStack main = living.getMainHandItem();
        return main.getItem() instanceof BlasterItem || main.is(TransformerRegistry.CYBERTRONIAN_WEAPON_TAG);
    }

    private static int partForHit(Player player, Vec3 hitPos) {
        if (hitPos == null) {
            return weightedRandomPart(player);
        }
        double rel = (hitPos.y - player.getY()) / Math.max(0.1D, player.getBbHeight());
        Vec3 look = player.getLookAngle();
        Vec3 to = hitPos.subtract(player.position());
        boolean leftSide = (look.x * to.z - look.z * to.x) > 0.0D;
        if (rel >= 0.78D) {
            return HEAD;
        }
        if (rel >= 0.5D) {
            return TORSO;
        }
        if (rel >= 0.28D) {
            return leftSide ? LEFT_ARM : RIGHT_ARM;
        }
        return leftSide ? LEFT_LEG : RIGHT_LEG;
    }

    private static int weightedRandomPart(Player player) {
        int roll = player.getRandom().nextInt(100);
        if (roll < 40) {
            return TORSO;
        }
        if (roll < 55) {
            return RIGHT_LEG;
        }
        if (roll < 70) {
            return LEFT_LEG;
        }
        if (roll < 78) {
            return RIGHT_ARM;
        }
        if (roll < 86) {
            return LEFT_ARM;
        }
        return HEAD;
    }

    private static void addDamage(Player player, int part, boolean burn, int amount) {
        int index = burn ? part + 6 : part;
        ModAttachmentsAndNetwork.DamageState state = player.getData(ModAttachmentsAndNetwork.DAMAGE_STATE);
        int current = state.level(index);
        if (current >= MAX_LEVEL) {
            return;
        }
        player.setData(ModAttachmentsAndNetwork.DAMAGE_STATE, state.withPart(index, current + amount));
        sync(player);
        player.level().playSound(null, player.blockPosition(),
                burn ? SoundEvents.FLINTANDSTEEL_USE : SoundEvents.ANVIL_USE,
                SoundSource.PLAYERS, 0.35F, burn ? 0.8F : 1.5F);
        if (player.level() instanceof ServerLevel serverLevel) {
            double mid = player.getY() + player.getBbHeight() * 0.5D;
            serverLevel.sendParticles(burn ? ParticleTypes.LAVA : ParticleTypes.CRIT,
                    player.getX(), mid, player.getZ(), 4, 0.3D, 0.4D, 0.3D, 0.02D);
        }
    }

    public static void tick(Player player) {
        if (player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped()) {
            return;
        }
        long now = player.level().getGameTime();
        applyDebuffs(player);
        healDents(player, now);
        dripEnergon(player, now);
    }

    private static void dripEnergon(Player player, long now) {
        int[] lv = levels(player);
        int heavy = 0;
        for (int i = 0; i < 6; i++) {
            if (lv[i] >= MAX_LEVEL) {
                heavy++;
                if (now % 10L == 0L && player.level() instanceof ServerLevel serverLevel) {
                    Vec3 pos = partOffset(player, i);
                    serverLevel.sendParticles(
                            new net.minecraft.core.particles.DustParticleOptions(
                                    new org.joml.Vector3f(0.62F, 0.25F, 0.95F), 0.9F),
                            pos.x, pos.y, pos.z, 1, 0.05D, 0.05D, 0.05D, 0.0D);
                }
            }
        }
        if (heavy > 0 && now % 20L == 0L) {
            ModAttachmentsAndNetwork.TransformerState state =
                    player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            float drained = Math.min(state.energon(), 0.6F * heavy);
            if (drained > 0.0F) {
                player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                        state.withEnergon(state.energon() - drained));
                TransformerActionHandler.syncEnergon(player);
                player.level().playSound(null, player.blockPosition(),
                        SoundEvents.POINTED_DRIPSTONE_DRIP_LAVA,
                        SoundSource.PLAYERS, 0.25F, 1.4F);
            }
        }
    }

    private static Vec3 partOffset(Player player, int part) {
        double h = player.getBbHeight();
        double w = player.getBbWidth();
        double relY = switch (part) {
            case HEAD -> 0.85D;
            case TORSO -> 0.62D;
            case RIGHT_ARM, LEFT_ARM -> 0.55D;
            default -> 0.28D;
        };
        double relX = switch (part) {
            case RIGHT_ARM -> -0.28D;
            case LEFT_ARM -> 0.28D;
            case RIGHT_LEG -> -0.15D;
            case LEFT_LEG -> 0.15D;
            default -> 0.0D;
        };
        Vec3 look = player.getLookAngle();
        Vec3 right = new Vec3(-look.z, 0.0D, look.x).normalize();
        return player.position()
                .add(right.scale(relX * w))
                .add(0.0D, relY * h, 0.0D);
    }

    private static void applyDebuffs(Player player) {
        int[] lv = levels(player);
        int legs = lv[RIGHT_LEG] + lv[LEFT_LEG];
        int arms = lv[RIGHT_ARM] + lv[LEFT_ARM];
        int head = lv[HEAD];
        if (legs > 0) {
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                    net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 45, Math.min(legs - 1, 2),
                    true, false));
        }
        if (arms > 0) {
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                    net.minecraft.world.effect.MobEffects.WEAKNESS, 45, Math.min(arms - 1, 2),
                    true, false));
        }
        if (head > 0) {
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                    net.minecraft.world.effect.MobEffects.DIG_SLOWDOWN, 45, Math.min(head - 1, 1),
                    true, false));
        }
    }

    private static void healDents(Player player, long now) {
        Long lastHurt = LAST_HURT.get(player.getUUID());
        if (lastHurt != null && now - lastHurt < DENT_HEAL_DELAY_TICKS) {
            return;
        }
        Long lastHeal = DENT_HEAL_TIMER.get(player.getUUID());
        if (lastHeal != null && now - lastHeal < DENT_HEAL_INTERVAL_TICKS) {
            return;
        }
        ModAttachmentsAndNetwork.DamageState state = player.getData(ModAttachmentsAndNetwork.DAMAGE_STATE);
        for (int i = 0; i < 6; i++) {
            int level = state.level(i);
            if (level > 0) {
                player.setData(ModAttachmentsAndNetwork.DAMAGE_STATE, state.withPart(i, level - 1));
                DENT_HEAL_TIMER.put(player.getUUID(), now);
                sync(player);
                return;
            }
        }
        DENT_HEAL_TIMER.remove(player.getUUID());
    }

    public static boolean repairBurns(Player repairer, Player target) {
        int[] lv = levels(target);
        int best = -1;
        int bestVal = 0;
        for (int i = 6; i < 12; i++) {
            if (lv[i] > bestVal) {
                bestVal = lv[i];
                best = i;
            }
        }
        if (best < 0) {
            if (repairer == target) {
                repairer.displayClientMessage(
                        Component.translatable("message.transformers_g1.repair_no_damage"), true);
            } else {
                repairer.displayClientMessage(
                        Component.translatable("message.transformers_g1.repair_target_clean"), true);
            }
            return false;
        }
        if (!consumeIron(repairer, REPAIR_IRON_COST)) {
            repairer.displayClientMessage(Component.translatable(
                    "message.transformers_g1.repair_need_iron", REPAIR_IRON_COST), true);
            return false;
        }
        boolean medic = isMedic(repairer);
        boolean self = repairer == target;
        int amount = self ? 1 : (medic ? 2 : 1);
        ModAttachmentsAndNetwork.DamageState state = target.getData(ModAttachmentsAndNetwork.DAMAGE_STATE);
        target.setData(ModAttachmentsAndNetwork.DAMAGE_STATE, state.withPart(best, bestVal - amount));
        sync(target);
        repairer.level().playSound(null, target.blockPosition(),
                SoundEvents.GRINDSTONE_USE, SoundSource.PLAYERS, 0.8F, 1.2F);
        if (repairer.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(ParticleTypes.WAX_ON,
                    target.getX(), target.getY() + target.getBbHeight() * 0.5D, target.getZ(),
                    8, 0.3D, 0.4D, 0.3D, 0.02D);
        }
        String partKey = partNameKey(best - 6);
        if (self) {
            repairer.displayClientMessage(Component.translatable(
                    "message.transformers_g1.repair_self", amount,
                    Component.translatable(partKey)), true);
        } else {
            repairer.displayClientMessage(Component.translatable(
                    "message.transformers_g1.repair_done", amount,
                    Component.translatable(partKey)), true);
        }
        if (target != repairer) {
            target.displayClientMessage(Component.translatable(
                    "message.transformers_g1.repair_by",
                    repairer.getName().getString()), true);
        }
        return true;
    }

    private static boolean isMedic(Player player) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        return state.ratchetEquipped()
                && "ratchet".equals(TransformerRegistry.byIndex(state.transformerIndex()).name());
    }

    private static boolean consumeIron(Player player, int count) {
        if (player.getAbilities().instabuild) {
            return true;
        }
        int found = 0;
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            if (player.getInventory().getItem(i).is(Items.IRON_INGOT)) {
                found += player.getInventory().getItem(i).getCount();
            }
        }
        if (found < count) {
            return false;
        }
        int left = count;
        for (int i = 0; i < player.getInventory().getContainerSize() && left > 0; i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (stack.is(Items.IRON_INGOT)) {
                int take = Math.min(left, stack.getCount());
                stack.shrink(take);
                left -= take;
            }
        }
        return true;
    }

    public static void reset(Player player) {
        player.setData(ModAttachmentsAndNetwork.DAMAGE_STATE, ModAttachmentsAndNetwork.DamageState.DEFAULT);
        LAST_HURT.remove(player.getUUID());
        DENT_HEAL_TIMER.remove(player.getUUID());
        sync(player);
    }

    public static void sync(Player player) {
        if (player instanceof ServerPlayer && !player.level().isClientSide) {
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                    new ModAttachmentsAndNetwork.SyncDamagePayload(player.getUUID(), levels(player)));
        }
    }

    public static String partNameKey(int part) {
        return switch (part) {
            case HEAD -> "hud.transformers_g1.part_head";
            case TORSO -> "hud.transformers_g1.part_torso";
            case RIGHT_ARM -> "hud.transformers_g1.part_right_arm";
            case LEFT_ARM -> "hud.transformers_g1.part_left_arm";
            case RIGHT_LEG -> "hud.transformers_g1.part_right_leg";
            default -> "hud.transformers_g1.part_left_leg";
        };
    }
}
