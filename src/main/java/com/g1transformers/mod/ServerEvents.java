package com.g1transformers.mod;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class ServerEvents {
    private static final Map<UUID, Long> RANGED_COOLDOWN = new ConcurrentHashMap<>();
    private static final Map<UUID, Long> MELEE_COOLDOWN = new ConcurrentHashMap<>();

    private static final ResourceLocation SCALE_MOD = modId("scale_modifier");
    private static final ResourceLocation STEP_MOD = modId("step_modifier");
    private static final ResourceLocation BLOCK_RANGE_MOD = modId("block_range_modifier");
    private static final ResourceLocation ENTITY_RANGE_MOD = modId("entity_range_modifier");
    private static final ResourceLocation SPEED_MOD = modId("alt_mode_speed");
    private static final ResourceLocation TRAILER_KB_MOD = modId("trailer_knockback");
    private static final ResourceLocation TRAILER_ARMOR_MOD = modId("trailer_armor");

    private static ResourceLocation modId(String path) {
        return ResourceLocation.fromNamespaceAndPath(G1TransformersMod.MODID, path);
    }

    private static final int WEAPON_SHOW_TICKS = 40;
    private static final int RANGED_COOLDOWN_TICKS = 12;

    // ------------------------------------------------------------------ packets

    public static void handleTransformToggle(ModNetwork.TransformTogglePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerData data = player.getData(ModAttachments.DATA);
            if (!data.character().isTransformer()) {
                return;
            }
            boolean toVehicle = !data.isVehicle();
            TransformerData next = data.withVehicle(toVehicle);
            setData(player, next);
            player.refreshDimensions();
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    toVehicle ? SoundEvents.PISTON_EXTEND : SoundEvents.PISTON_CONTRACT,
                    SoundSource.PLAYERS, 1.0F, 0.7F);
        });
    }

    public static void handleMeleeAttack(ModNetwork.MeleeAttackPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerData data = player.getData(ModAttachments.DATA);
            if (!data.character().isTransformer() || data.isVehicle()
                    || !meleeReady(player)) {
                return;
            }
            MELEE_COOLDOWN.put(player.getUUID(), player.level().getGameTime() + 10);
            setWeapon(player, data, 1);
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1.2F,
                    payload.hand() == 1 ? 0.75F : 0.6F);
            float damage = data.character() == TransformerCharacter.OPTIMUS ? 12.0F
                    : data.character() == TransformerCharacter.STARSCREAM ? 10.0F : 8.0F;
            float range = 3.5F * data.character().scaleMultiplier();
            Vec3 look = player.getLookAngle();
            List<LivingEntity> targets = player.level().getEntitiesOfClass(LivingEntity.class,
                    player.getBoundingBox().inflate(range),
                    target -> target != player && target.isAlive()
                            && target.position().subtract(player.position()).normalize().dot(look) > 0.35D);
            for (LivingEntity target : targets) {
                target.hurt(player.damageSources().playerAttack(player), damage);
                target.push(look.x * 0.6D, 0.35D, look.z * 0.6D);
                target.level().addParticle(ParticleTypes.CRIT, target.getX(),
                        target.getY() + target.getBbHeight() * 0.5D, target.getZ(), 0.1D, 0.1D, 0.1D);
            }
        });
    }

    public static void handleRangedAttack(ModNetwork.RangedAttackPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerData data = player.getData(ModAttachments.DATA);
            if (!data.character().isTransformer() || !rangedReady(player)) {
                return;
            }
            RANGED_COOLDOWN.put(player.getUUID(), player.level().getGameTime() + RANGED_COOLDOWN_TICKS);
            setWeapon(player, data, 2);
            fireRay(player, data.character());
        });
    }

    public static void handleCombatMode(ModNetwork.CombatModePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerData data = player.getData(ModAttachments.DATA);
            if (!data.character().isTransformer() || data.isVehicle()) {
                return;
            }
            int mode = Math.max(TransformerData.COMBAT_NONE,
                    Math.min(TransformerData.COMBAT_RANGED, payload.mode()));
            TransformerData next = data.withCombatMode(mode);
            if (mode != TransformerData.COMBAT_RANGED && data.weaponMode() == 2) {
                next = next.withWeapon(0, 0);
            }
            if (mode == TransformerData.COMBAT_RANGED) {
                next = next.withWeapon(2, 100);
            }
            if (mode == TransformerData.COMBAT_MELEE) {
                next = next.withWeapon(1, 100);
            }
            player.setData(ModAttachments.DATA, next);
            sync(player);
        });
    }

    public static void handleSpecialAbility(ModNetwork.SpecialAbilityPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerData data = player.getData(ModAttachments.DATA);
            if (!data.character().isTransformer()) {
                return;
            }
            switch (data.character()) {
                case OPTIMUS -> optimusSpecial(player, data);
                case RATCHET -> ratchetSpecial(player, data);
                case STARSCREAM -> starscreamSpecial(player, data);
                case SOUNDWAVE -> soundwaveSpecial(player, data);
                default -> {
                }
            }
        });
    }

    // ------------------------------------------------------------------ abilities

    private static void optimusSpecial(Player player, TransformerData data) {
        if (data.isVehicle()) {
            setData(player, data.withTrailer(!data.hasTrailer()));
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.CHAIN_PLACE, SoundSource.PLAYERS, 1.0F, 0.8F);
        } else {
            player.push(player.getLookAngle().x * 0.9D, 0.55D, player.getLookAngle().z * 0.9D);
            player.hurtMarked = true;
            player.level().addParticle(ParticleTypes.EXPLOSION,
                    player.getX(), player.getY() + 0.2D, player.getZ(), 0, 0, 0);
            for (LivingEntity target : player.level().getEntitiesOfClass(LivingEntity.class,
                    player.getBoundingBox().inflate(5.0D), target -> target != player && target.isAlive())) {
                Vec3 away = target.position().subtract(player.position()).normalize();
                target.push(away.x * 1.1D, 0.5D, away.z * 1.1D);
                target.hurt(player.damageSources().playerAttack(player), 6.0F);
            }
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.9F, 1.1F);
        }
    }

    private static void ratchetSpecial(Player player, TransformerData data) {
        for (LivingEntity ally : player.level().getEntitiesOfClass(LivingEntity.class,
                player.getBoundingBox().inflate(5.0D),
                target -> target.isAlive() && (target == player || allyFilter(player, target)))) {
            ally.heal(8.0F);
            ally.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 120, 1));
            ally.removeAllEffects();
            player.level().addParticle(ParticleTypes.HEART, ally.getX(),
                    ally.getY() + ally.getBbHeight() + 0.3D, ally.getZ(), 0, 0.1D, 0);
        }
        if (data.isVehicle()) {
            for (int i = 0; i < 10; i++) {
                double angle = Math.PI * 2.0D * i / 10.0D;
                player.level().addParticle(ParticleTypes.HEART,
                        player.getX() + Math.cos(angle) * 2.5D,
                        player.getY() + 1.0D + 0.4D * (i % 3),
                        player.getZ() + Math.sin(angle) * 2.5D, 0, 0.1D, 0);
            }
            AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
            if (speed != null) {
                speed.removeModifier(SPEED_MOD);
                speed.addTransientModifier(new AttributeModifier(SPEED_MOD, 0.8D,
                        AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            }
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.PLAYERS, 1.5F, 1.2F);
        } else {
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.8F, 1.4F);
        }
    }

    private static void soundwaveSpecial(Player player, TransformerData data) {
        if (data.isVehicle()) {
            sonicWave(player);
            return;
        }
        ejectCassettes(player);
    }

    private static void ejectCassettes(Player player) {
        clearExpiredPets(player);
        long now = player.level().getGameTime();
        List<UUID> petIds = new java.util.ArrayList<>();
        String[] names = {"Ravage", "Laserbeak"};
        for (int i = 0; i < names.length; i++) {
            net.minecraft.world.entity.animal.Wolf wolf = net.minecraft.world.entity.EntityType.WOLF.create(player.level());
            if (wolf == null) {
                continue;
            }
            wolf.moveTo(player.getX(), player.getY(), player.getZ(), player.getYRot(), 0.0F);
            wolf.setTame(true, true);
            wolf.setOwnerUUID(player.getUUID());
            wolf.setCustomName(net.minecraft.network.chat.Component.literal(names[i]));
            wolf.addEffect(new MobEffectInstance(MobEffects.GLOWING, 600, 0));
            wolf.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 600, 1));
            player.level().addFreshEntity(wolf);
            petIds.add(wolf.getUUID());
        }
        SUMMONED_PETS.put(player.getUUID(), new SummonedPets(petIds, now + 600L));
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.PLAYERS, 1.2F, 0.6F);
    }

    private static void sonicWave(Player player) {
        for (LivingEntity target : player.level().getEntitiesOfClass(LivingEntity.class,
                player.getBoundingBox().inflate(6.0D),
                target -> target != player && target.isAlive() && !allyFilter(player, target))) {
            Vec3 away = target.position().subtract(player.position()).normalize();
            target.push(away.x * 0.8D, 0.4D, away.z * 0.8D);
            target.hurtMarked = true;
            target.hurt(player.damageSources().playerAttack(player), 8.0F);
            target.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 60, 0));
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2));
        }
        for (int i = 0; i < 12; i++) {
            double angle = Math.PI * 2.0D * i / 12.0D;
            player.level().addParticle(ParticleTypes.SONIC_BOOM,
                    player.getX() + Math.cos(angle) * 2.0D,
                    player.getY() + 0.5D,
                    player.getZ() + Math.sin(angle) * 2.0D, 0, 0, 0);
        }
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.WARDEN_SONIC_BOOM, SoundSource.PLAYERS, 1.0F, 1.4F);
    }

    private record SummonedPets(List<UUID> petIds, long expireAt) {
    }

    private static final Map<UUID, SummonedPets> SUMMONED_PETS = new HashMap<>();

    private static void clearExpiredPets(Player player) {
        SummonedPets pets = SUMMONED_PETS.get(player.getUUID());
        if (pets == null) {
            return;
        }
        if (player.level().getGameTime() < pets.expireAt()) {
            return;
        }
        if (!(player.level() instanceof net.minecraft.server.level.ServerLevel serverLevel)) {
            return;
        }
        for (UUID petId : pets.petIds()) {
            if (serverLevel.getEntity(petId) instanceof net.minecraft.world.entity.animal.Wolf wolf) {
                wolf.discard();
            }
        }
        SUMMONED_PETS.remove(player.getUUID());
    }

    private static boolean allyFilter(Player player, LivingEntity target) {
        return !(target instanceof net.minecraft.world.entity.monster.Monster);
    }

    private static void starscreamSpecial(Player player, TransformerData data) {
        Vec3 look = player.getLookAngle();
        if (data.isVehicle()) {
            player.level().addParticle(ParticleTypes.CLOUD,
                    player.getX(), player.getY() + 1.0D, player.getZ(), 0.0D, 0.1D, 0.0D);
            player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 0.8F, 1.6F);
            return;
        }
        player.push(look.x * 0.8D, 1.0D, look.z * 0.8D);
        player.hurtMarked = true;
        player.level().addParticle(ParticleTypes.FLAME, player.getX(),
                player.getY() + 0.5D, player.getZ(), -look.x, -look.y, -look.z);
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.ELYTRA_FLYING, SoundSource.PLAYERS, 1.0F, 0.7F);
    }

    // ------------------------------------------------------------------ ranged rays

    private static void fireRay(Player player, TransformerCharacter character) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        double reach = 40.0D;
        LivingEntity hit = raycastEntity(player, eye, look, reach);
        switch (character) {
            case OPTIMUS -> {
                beam(player.level(), eye, look, hit == null ? reach : eye.distanceTo(hit.position()),
                        ParticleTypes.END_ROD);
                player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                        SoundEvents.BLAZE_SHOOT, SoundSource.PLAYERS, 1.0F, 1.6F);
                if (hit != null) {
                    hit.hurt(player.damageSources().playerAttack(player), 10.0F);
                }
            }
            case RATCHET -> {
                beam(player.level(), eye, look, hit == null ? reach : eye.distanceTo(hit.position()),
                        ParticleTypes.HAPPY_VILLAGER);
                player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                        SoundEvents.EXPERIENCE_ORB_PICKUP, SoundSource.PLAYERS, 1.0F, 0.8F);
                if (hit != null) {
                    if (allyFilter(player, hit)) {
                        hit.heal(6.0F);
                        hit.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 1));
                    } else {
                        hit.hurt(player.damageSources().playerAttack(player), 4.0F);
                        hit.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1));
                    }
                }
            }
            case STARSCREAM -> {
                Vec3 right = new Vec3(-look.z, 0.0D, look.x).normalize().scale(0.25D);
                beam(player.level(), eye.add(right), look, hit == null ? reach : eye.distanceTo(hit.position()),
                        ParticleTypes.PORTAL);
                beam(player.level(), eye.subtract(right), look, hit == null ? reach : eye.distanceTo(hit.position()),
                        ParticleTypes.DRAGON_BREATH);
                player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                        SoundEvents.GHAST_SHOOT, SoundSource.PLAYERS, 0.8F, 1.4F);
                if (hit != null) {
                    hit.hurt(player.damageSources().playerAttack(player), 7.0F);
                    hit.igniteForSeconds(4.0F);
                    hit.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 80, 0));
                }
            }
            default -> {
            }
        }
    }

    private static LivingEntity raycastEntity(Player player, Vec3 eye, Vec3 look, double reach) {
        Vec3 end = eye.add(look.scale(reach));
        LivingEntity best = null;
        double bestDist = reach;
        for (LivingEntity target : player.level().getEntitiesOfClass(LivingEntity.class,
                player.getBoundingBox().expandTowards(look.scale(reach)).inflate(2.0D),
                target -> target != player && target.isAlive())) {
            Vec3 toTarget = target.position().add(0.0D, target.getBbHeight() * 0.5D, 0.0D).subtract(eye);
            double along = toTarget.dot(look);
            if (along < 0.0D || along > bestDist) {
                continue;
            }
            Vec3 closest = eye.add(look.scale(along));
            if (closest.distanceToSqr(target.position().add(0.0D, target.getBbHeight() * 0.5D, 0.0D))
                    < Math.pow(target.getBbWidth() * 0.6D + 0.4D, 2)) {
                best = target;
                bestDist = along;
            }
        }
        return best;
    }

    private static void beam(net.minecraft.world.level.Level level, Vec3 from, Vec3 look, double length,
                             net.minecraft.core.particles.SimpleParticleType particle) {
        for (double d = 1.0D; d < length; d += 1.2D) {
            Vec3 point = from.add(look.scale(d));
            level.addParticle(particle, point.x, point.y, point.z, 0.0D, 0.0D, 0.0D);
        }
    }

    // ------------------------------------------------------------------ attributes

    public static void onPlayerTick(PlayerTickEvent.Post event) {
        Player player = event.getEntity();
        if (player.level().isClientSide) {
            return;
        }
        clearExpiredPets(player);
        TransformerData data = player.getData(ModAttachments.DATA);
        if (data.transformProgress() > 0 || data.weaponTimer() > 0) {
            TransformerData ticked = data.tickProgress();
            boolean weaponExpired = data.weaponTimer() > 0 && ticked.weaponTimer() == 0;
            player.setData(ModAttachments.DATA, ticked);
            if (weaponExpired) {
                sync(player);
            }
        }
        if (data.combatMode() != TransformerData.COMBAT_NONE && !data.isVehicle()
                && player.getData(ModAttachments.DATA).weaponTimer() < 20) {
            player.setData(ModAttachments.DATA, player.getData(ModAttachments.DATA)
                    .withWeapon(data.combatMode() == TransformerData.COMBAT_MELEE ? 1 : 2, 100));
            sync(player);
        }
        applyFormAttributes(player, data.character(), data.isVehicle(), data.hasTrailer());
        if (data.character() == TransformerCharacter.SOUNDWAVE) {
            float targetHeight = data.isVehicle() ? 1.0F : 6.0F;
            if (Math.abs(player.getBbHeight() - targetHeight) > 0.05F) {
                player.refreshDimensions();
            }
        }
        if (!data.character().isTransformer()) {
            return;
        }
        if (data.isVehicle()) {
            player.resetFallDistance();
            player.fallDistance = 0.0F;
            if (data.character() == TransformerCharacter.STARSCREAM) {
                var abilities = player.getAbilities();
                if (!abilities.mayfly || !abilities.flying) {
                    abilities.mayfly = true;
                    abilities.flying = true;
                    player.onUpdateAbilities();
                }
            }
            if (player.isSprinting()) {
                applyBoost(player, data.character());
            }
        } else {
            var abilities = player.getAbilities();
            if (abilities.mayfly && !player.isCreative()) {
                abilities.mayfly = false;
                abilities.flying = false;
                player.onUpdateAbilities();
            }
        }
    }

    private static void applyFormAttributes(Player player, TransformerCharacter character,
                                            boolean vehicle, boolean hasTrailer) {
        if (!character.isTransformer()) {
            removeModifier(player, Attributes.SCALE, SCALE_MOD);
            removeModifier(player, Attributes.STEP_HEIGHT, STEP_MOD);
            removeModifier(player, Attributes.BLOCK_INTERACTION_RANGE, BLOCK_RANGE_MOD);
            removeModifier(player, Attributes.ENTITY_INTERACTION_RANGE, ENTITY_RANGE_MOD);
            removeModifier(player, Attributes.MOVEMENT_SPEED, SPEED_MOD);
            removeModifier(player, Attributes.KNOCKBACK_RESISTANCE, TRAILER_KB_MOD);
            removeModifier(player, Attributes.ARMOR, TRAILER_ARMOR_MOD);
            return;
        }
        float scale = character.scaleMultiplier();
        double vehicleScale = vehicle && character == TransformerCharacter.STARSCREAM
                ? 1.5D / (character.vehicleHeight() * 0.85D) - 1.0D
                : vehicle && character == TransformerCharacter.SOUNDWAVE
                ? 0.65D / 1.62D - 1.0D : 0.0D;
        setModifier(player, Attributes.SCALE, SCALE_MOD, vehicle ? vehicleScale : scale - 1.0D,
                AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        double step = vehicle ? 0.6D
                : character == TransformerCharacter.OPTIMUS ? 1.4D : 0.3D;
        setModifier(player, Attributes.STEP_HEIGHT, STEP_MOD, step,
                AttributeModifier.Operation.ADD_VALUE);
        double blockRange = vehicle ? 5.5D : (character == TransformerCharacter.OPTIMUS ? 11.0D : 8.0D);
        setModifier(player, Attributes.BLOCK_INTERACTION_RANGE, BLOCK_RANGE_MOD, blockRange - 4.5D,
                AttributeModifier.Operation.ADD_VALUE);
        double entityRange = vehicle ? 5.0D : (character == TransformerCharacter.OPTIMUS ? 11.0D : 8.0D);
        setModifier(player, Attributes.ENTITY_INTERACTION_RANGE, ENTITY_RANGE_MOD, entityRange - 3.0D,
                AttributeModifier.Operation.ADD_VALUE);
        double speed = vehicle ? (character == TransformerCharacter.OPTIMUS ? 0.6D
                : character == TransformerCharacter.RATCHET ? 0.35D
                : character == TransformerCharacter.SOUNDWAVE ? 0.1D : 0.0D) : 0.0D;
        setModifier(player, Attributes.MOVEMENT_SPEED, SPEED_MOD, speed,
                AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (hasTrailer) {
            setModifier(player, Attributes.KNOCKBACK_RESISTANCE, TRAILER_KB_MOD, 0.6D,
                    AttributeModifier.Operation.ADD_VALUE);
            setModifier(player, Attributes.ARMOR, TRAILER_ARMOR_MOD, 8.0D,
                    AttributeModifier.Operation.ADD_VALUE);
        } else {
            removeModifier(player, Attributes.KNOCKBACK_RESISTANCE, TRAILER_KB_MOD);
            removeModifier(player, Attributes.ARMOR, TRAILER_ARMOR_MOD);
        }
    }

    private static void setModifier(Player player, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                    ResourceLocation id, double amount, AttributeModifier.Operation operation) {
        AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        if (instance.getModifier(id) instanceof AttributeModifier existing && existing.amount() == amount) {
            return;
        }
        instance.removeModifier(id);
        if (amount != 0.0D) {
            instance.addTransientModifier(new AttributeModifier(id, amount, operation));
        }
    }

    private static void removeModifier(Player player, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                       ResourceLocation id) {
        AttributeInstance instance = player.getAttribute(attribute);
        if (instance != null) {
            instance.removeModifier(id);
        }
    }

    private static void applyBoost(Player player, TransformerCharacter character) {
        if (character == TransformerCharacter.STARSCREAM) {
            return;
        }
        Vec3 look = player.getLookAngle();
        if (player.onGround()) {
            player.push(look.x * 0.28D, 0.0D, look.z * 0.28D);
            player.hurtMarked = true;
        }
    }

    // ------------------------------------------------------------------ hitbox

    public static void onEntitySize(EntityEvent.Size event) {
        if (!(event.getEntity() instanceof Player player)) {
            return;
        }
        TransformerData data = player.getData(ModAttachments.DATA);
        if (!data.character().isTransformer() || !data.isVehicle()) {
            return;
        }
        if (data.character() == TransformerCharacter.SOUNDWAVE) {
            event.setNewSize(EntityDimensions.scalable(1.0F, 1.0F));
            return;
        }
        event.setNewSize(EntityDimensions.scalable(data.character().vehicleWidth(),
                data.character().vehicleHeight()));
    }

    // ------------------------------------------------------------------ sync

    public static void onPlayerLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer serverPlayer) {
            sync(serverPlayer);
        }
    }

    public static void onPlayerRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer serverPlayer) {
            serverPlayer.refreshDimensions();
            sync(serverPlayer);
        }
    }

    public static void onPlayerChangedDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer serverPlayer) {
            serverPlayer.refreshDimensions();
            sync(serverPlayer);
        }
    }

    public static void onStartTracking(PlayerEvent.StartTracking event) {
        if (event.getTarget() instanceof ServerPlayer target
                && event.getEntity() instanceof ServerPlayer tracker) {
            TransformerData data = target.getData(ModAttachments.DATA);
            PacketDistributor.sendToPlayer(tracker, new ModNetwork.SyncDataPayload(target.getId(),
                    data.character().ordinal(), data.isVehicle(), data.hasTrailer(),
                    data.weaponMode(), data.weaponTimer(), data.combatMode()));
        }
    }

    public static void sync(Player player) {
        TransformerData data = player.getData(ModAttachments.DATA);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new ModNetwork.SyncDataPayload(player.getId(), data.character().ordinal(), data.isVehicle(),
                        data.hasTrailer(), data.weaponMode(), data.weaponTimer(), data.combatMode()));
    }

    private static void setData(Player player, TransformerData data) {
        player.setData(ModAttachments.DATA, data);
        if (player instanceof ServerPlayer serverPlayer) {
            serverPlayer.refreshDimensions();
            sync(serverPlayer);
        }
    }

    private static void setWeapon(Player player, TransformerData data, int mode) {
        player.setData(ModAttachments.DATA, data.withWeapon(mode, WEAPON_SHOW_TICKS));
        sync(player);
    }

    private static boolean meleeReady(Player player) {
        return player.level().getGameTime() >= MELEE_COOLDOWN.getOrDefault(player.getUUID(), 0L);
    }

    private static boolean rangedReady(Player player) {
        return player.level().getGameTime() >= RANGED_COOLDOWN.getOrDefault(player.getUUID(), 0L);
    }

    // ------------------------------------------------------------------ /g1 commands

    private static final SuggestionProvider<CommandSourceStack> CHARACTER_SUGGESTIONS =
            (context, builder) -> SharedSuggestionProvider.suggest(
                    java.util.Arrays.stream(TransformerCharacter.VALUES)
                            .filter(TransformerCharacter::isTransformer)
                            .map(TransformerCharacter::animPrefix)::iterator,
                    builder);

    public static void registerCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("g1")
                .requires(source -> source.hasPermission(2))
                .then(Commands.literal("set")
                        .then(Commands.argument("player", EntityArgument.player())
                                .then(Commands.argument("transformer", StringArgumentType.word())
                                        .suggests(CHARACTER_SUGGESTIONS)
                                        .executes(ServerEvents::executeSet))))
                .then(Commands.literal("clear")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ServerEvents::executeClear))));
    }

    private static int executeSet(CommandContext<CommandSourceStack> context) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer target = EntityArgument.getPlayer(context, "player");
        String name = StringArgumentType.getString(context, "transformer");
        TransformerCharacter character = TransformerCharacter.byName(name);
        if (!character.isTransformer() || !character.animPrefix().equalsIgnoreCase(name)) {
            context.getSource().sendFailure(Component.translatable("message.g1transformers.unknown", name));
            return 0;
        }
        setData(target, new TransformerData(character, false, 0, false, 0, 0, TransformerData.COMBAT_NONE));
        context.getSource().sendSuccess(() -> Component.translatable("message.g1transformers.command_set",
                target.getName(), Component.translatable(character.translationKey())), true);
        return 1;
    }

    private static int executeClear(CommandContext<CommandSourceStack> context) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer target = EntityArgument.getPlayer(context, "player");
        setData(target, TransformerData.DEFAULT);
        context.getSource().sendSuccess(() -> Component.translatable("message.g1transformers.command_clear",
                target.getName()), true);
        return 1;
    }

    private ServerEvents() {
    }
}
