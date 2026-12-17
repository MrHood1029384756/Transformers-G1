package com.example.examplemod;

import com.example.examplemod.client.EnergonHudAndCamera;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.Unbreakable;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.List;

public final class TransformerActionHandler {
    private static final net.minecraft.resources.ResourceLocation MORPH_MAX_HEALTH =
            TransformersG1Mod.id("morph_max_health");
    private static final net.minecraft.resources.ResourceLocation MORPH_ARMOR =
            TransformersG1Mod.id("morph_armor");
    private static final net.minecraft.resources.ResourceLocation MORPH_ARMOR_TOUGHNESS =
            TransformersG1Mod.id("morph_armor_toughness");
    private static final net.minecraft.resources.ResourceLocation MORPH_KNOCKBACK_RESISTANCE =
            TransformersG1Mod.id("morph_knockback_resistance");
    private static final net.minecraft.resources.ResourceLocation MORPH_REACH_BLOCK =
            TransformersG1Mod.id("morph_reach_block");
    private static final net.minecraft.resources.ResourceLocation MORPH_REACH_ENTITY =
            TransformersG1Mod.id("morph_reach_entity");

    public static final double MORPH_INTERACTION_RANGE = 6.0D;

    public static final float ENERGON_MAX = 100.0F;
    public static final float TRANSFORM_COST = 1.0F;
    public static final float ENERGON_RATION_VALUE = 25.0F;

    private static final java.util.Map<java.util.UUID, Boolean> MUSIC_PLAYING =
            new java.util.concurrent.ConcurrentHashMap<>();

    private TransformerActionHandler() {
    }

    public static void handleTransformOnServer(ModAttachmentsAndNetwork.TransformPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> transformPlayer(context.player(), payload.targetForm()));
    }

    public static boolean transformPlayer(Player player, int targetForm) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (state.energon() < TRANSFORM_COST) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.no_energon"), true);
            return false;
        }
        if (isMusicPlaying(player)) {
            stopMusic(player);
        }
        if (player.isPassenger()) {
            player.stopRiding();
        }
        int newForm = targetForm < 0 ? (state.form() == 0 ? 1 : 0) : Math.floorMod(targetForm, 2);
        ModAttachmentsAndNetwork.TransformerState updated = state
                .withForm(newForm)
                .withEnergon(state.energon() - TRANSFORM_COST)
                .withCombat(newForm == 1
                                && TransformerRegistry.isMegatron(
                                        TransformerRegistry.byIndex(state.transformerIndex()).name())
                                ? CombatStance.RANGED
                                : CombatStance.DEFAULT,
                        newForm == 1 ? false : state.axeActive())
                .withTrailer(newForm == 0 ? false : state.hasTrailer());
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, updated);
        syncEnergon(player);
        writeFormToArmor(player, newForm);
        writeCombatToArmor(player);
        playTransformSound(player);
        if (player.level() instanceof net.minecraft.server.level.ServerLevel serverLevel) {
            double midY = player.getY() + player.getBbHeight() * 0.5D;
            serverLevel.sendParticles(net.minecraft.core.particles.ParticleTypes.CAMPFIRE_COSY_SMOKE,
                    player.getX(), midY, player.getZ(), 10, 0.5D, 0.7D, 0.5D, 0.02D);
            serverLevel.sendParticles(net.minecraft.core.particles.ParticleTypes.ELECTRIC_SPARK,
                    player.getX(), midY, player.getZ(), 25, 0.6D, 0.9D, 0.6D, 0.12D);
        }
        if (player.getVehicle() instanceof RatchetEntity ratchet) {
            ratchet.setForm(newForm);
        }
        if (newForm == 1) {
            VehicleSeats.spawnVehicleSeats(player);
        } else {
            VehicleSeats.removeVehicleSeats(player);
            VehicleSeats.removeTrailerSeats(player);
        }
        player.refreshDimensions();
        return true;
    }

    public static void handleAttackOnServer(ModAttachmentsAndNetwork.AttackPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            if (!(player.getVehicle() instanceof RatchetEntity ratchet) || ratchet.isVehicleForm()) {
                return;
            }
            AABB box = player.getBoundingBox().inflate(4.0D);
            List<LivingEntity> targets = player.level().getEntitiesOfClass(LivingEntity.class, box,
                    e -> e.isAlive() && e != player && e != ratchet && !(e instanceof RatchetEntity));
            if (!targets.isEmpty()) {
                ratchet.doHurtTarget(targets.get(0));
            }
        });
    }

    public static void handleSetTransformerOnServer(ModAttachmentsAndNetwork.SetTransformerPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withTransformer(payload.index()));
            syncEnergon(player);
        });
    }

    public static void handleMusicOnServer(ModAttachmentsAndNetwork.MusicActionPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            switch (payload.action()) {
                case 1 -> stopMusic(player);
                case 2 -> toggleMusic(player);
                case 3 -> playMusic(player,
                        nextTrack(player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).currentTrack()));
                default -> playMusic(player, payload.track().isEmpty()
                        ? nextTrack(player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).currentTrack())
                        : payload.track());
            }
        });
    }

    public static void handleMusicBroadcastOnClient(ModAttachmentsAndNetwork.MusicBroadcastPayload payload,
                                                    IPayloadContext context) {
        context.enqueueWork(() ->
                com.example.examplemod.client.SoundwaveMusicClient.onBroadcast(payload));
    }

    public static void toggleMusic(Player player) {
        if (isMusicPlaying(player)) {
            stopMusic(player);
        } else {
            ModAttachmentsAndNetwork.TransformerState state =
                    player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            String track = state.currentTrack().isEmpty()
                    ? TransformerRegistry.MUSIC_TRACKS.get(0)
                    : state.currentTrack();
            playMusic(player, track);
        }
    }

    public static boolean isMusicPlaying(Player player) {
        return MUSIC_PLAYING.getOrDefault(player.getUUID(), false);
    }

    public static void playMusic(Player player, String track) {
        var sound = TransformerRegistry.MUSIC.get(track);
        if (sound == null) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withTrack(track));
        MUSIC_PLAYING.put(player.getUUID(), true);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new ModAttachmentsAndNetwork.MusicBroadcastPayload(player.getUUID(), track, true));
        player.displayClientMessage(Component.translatable("command.transformers_g1.music_playing", track), true);
        if (player.getVehicle() instanceof Player carrier) {
            carrier.displayClientMessage(Component.translatable("command.transformers_g1.music_playing", track), true);
        }
    }

    public static void stopMusic(Player player) {
        MUSIC_PLAYING.put(player.getUUID(), false);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new ModAttachmentsAndNetwork.MusicBroadcastPayload(player.getUUID(), "", false));
        player.displayClientMessage(Component.translatable("command.transformers_g1.music_stopped"), true);
        if (player.getVehicle() instanceof Player carrier) {
            carrier.displayClientMessage(Component.translatable("command.transformers_g1.music_stopped"), true);
        }
    }

    public static void handleStateSyncOnClient(ModAttachmentsAndNetwork.SyncTransformerPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            EnergonHudAndCamera.ClientState.set(payload.energon(), payload.form(), payload.stance(), payload.axeActive());
            EnergonHudAndCamera.ClientState.refreshPlayerDimensions();
        });
    }

    public static boolean toggleMedStation(Player player) {
        List<MedStationEntity> owned = player.level().getEntitiesOfClass(MedStationEntity.class,
                player.getBoundingBox().inflate(48.0D),
                s -> player.getUUID().equals(s.getOwnerUUID()));
        boolean recalled = !owned.isEmpty();
        for (MedStationEntity station : owned) {
            station.playDeploySound(false);
            station.discard();
        }
        if (recalled) {
            player.displayClientMessage(
                    Component.translatable("message.transformers_g1.station_recalled"), true);
            return true;
        }
        Vec3 look = player.getLookAngle();
        MedStationEntity station = new MedStationEntity(TransformerRegistry.MED_STATION.get(), player.level());
        station.setOwner(player);
        station.setPos(player.getX() + look.x * 3.0D, player.getY(), player.getZ() + look.z * 3.0D);
        station.setYRot(player.getYRot());
        player.level().addFreshEntity(station);
        station.playDeploySound(true);
        player.displayClientMessage(
                Component.translatable("message.transformers_g1.station_summoned"), true);
        return true;
    }

    public static String nextTrack(String current) {
        List<String> tracks = TransformerRegistry.MUSIC_TRACKS;
        int i = tracks.indexOf(current);
        return tracks.get((i + 1) % tracks.size());
    }

    public static void addEnergon(Player player, float amount) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        float newEnergon = Math.min(ENERGON_MAX, state.energon() + amount);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withEnergon(newEnergon));
        syncEnergon(player);
    }

    public static void setEnergon(Player player, float amount) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withEnergon(Math.clamp(amount, 0.0F, ENERGON_MAX)));
        syncEnergon(player);
    }

    public static void syncEnergon(Player player) {
        if (player instanceof ServerPlayer serverPlayer && !player.level().isClientSide) {
            ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            PacketDistributor.sendToPlayer(serverPlayer,
                    new ModAttachmentsAndNetwork.SyncTransformerPayload(state.energon(), state.form(),
                            state.combatStance().ordinal(), state.axeActive(), state.abilityCooldown()));
        }
    }

    public static final List<EquipmentSlot> ARMOR_SLOTS = List.of(
            EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET);

    public static boolean equipRatchet(Player player) {
        return equipRatchet(player, false);
    }

    public static boolean equipRatchet(Player player, boolean silent) {
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            player.setItemSlot(slot, createArmorStack(slot));
        }
        armorSetData(player, true);
        writeCombatToArmor(player);
        giveBlaster(player);
        player.refreshDimensions();
        applyStatsModifiers(player);
        player.setHealth((float) player.getMaxHealth());
        if (!silent) {
            player.displayClientMessage(Component.translatable("command.transformers_g1.ratchet_set",
                    player.getName().getString()), true);
        }
        return true;
    }

    public static boolean clearRatchet(Player player) {
        boolean had = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped();
        stopMusic(player);
        if (player.isPassenger()) {
            player.stopRiding();
        }
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            player.setItemSlot(slot, ItemStack.EMPTY);
        }
        removeBlasters(player);
        DamageDecalSystem.reset(player);
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                state.withCombat(CombatStance.DEFAULT, false).withTrailer(false));
        armorSetData(player, false);
        VehicleSeats.removeVehicleSeats(player);
        VehicleSeats.removeTrailerSeats(player);
        if (had) {
            clearStatsModifiers(player);
            player.refreshDimensions();
            player.displayClientMessage(Component.translatable("command.transformers_g1.ratchet_cleared",
                    player.getName().getString()), true);
        }
        return had;
    }

    public static void enforceRatchetArmor(Player player) {
        if (player.level().isClientSide
                || !player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()) {
            return;
        }
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            if (!(player.getItemBySlot(slot).getItem() instanceof RatchetArmorItem)) {
                equipRatchet(player, true);
                return;
            }
        }
        applyStatsModifiers(player);
    }

    public static void applyStatsModifiers(Player player) {
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped()) {
            return;
        }
        CombatStats stats = TransformerRegistry.byIndex(state.transformerIndex()).stats();
        addModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH,
                MORPH_MAX_HEALTH, stats.maxHealth() - 20.0D);
        addModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.ARMOR,
                MORPH_ARMOR, stats.armor());
        addModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.ARMOR_TOUGHNESS,
                MORPH_ARMOR_TOUGHNESS, stats.armorToughness());
        addModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE,
                MORPH_KNOCKBACK_RESISTANCE, stats.knockbackResistance());
        addModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.BLOCK_INTERACTION_RANGE,
                MORPH_REACH_BLOCK,
                MORPH_INTERACTION_RANGE
                        - net.minecraft.world.entity.ai.attributes.Attributes.BLOCK_INTERACTION_RANGE.value().getDefaultValue());
        addModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.ENTITY_INTERACTION_RANGE,
                MORPH_REACH_ENTITY,
                MORPH_INTERACTION_RANGE
                        - net.minecraft.world.entity.ai.attributes.Attributes.ENTITY_INTERACTION_RANGE.value().getDefaultValue());
    }

    public static void clearStatsModifiers(Player player) {
        removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH, MORPH_MAX_HEALTH);
        removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.ARMOR, MORPH_ARMOR);
        removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.ARMOR_TOUGHNESS,
                MORPH_ARMOR_TOUGHNESS);
        removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE,
                MORPH_KNOCKBACK_RESISTANCE);
        removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.BLOCK_INTERACTION_RANGE,
                MORPH_REACH_BLOCK);
        removeModifier(player, net.minecraft.world.entity.ai.attributes.Attributes.ENTITY_INTERACTION_RANGE,
                MORPH_REACH_ENTITY);
        player.setHealth(Math.min(player.getHealth(), 20.0F));
    }

    private static void addModifier(Player player,
                                    net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                    net.minecraft.resources.ResourceLocation id, double amount) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        net.minecraft.world.entity.ai.attributes.AttributeModifier existing = instance.getModifier(id);
        if (existing != null && Math.abs(existing.amount() - amount) < 1.0E-4D) {
            return;
        }
        if (existing != null) {
            instance.removeModifier(id);
        }
        instance.addTransientModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(
                id, amount, net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_VALUE));
    }

    private static void removeModifier(Player player,
                                       net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                       net.minecraft.resources.ResourceLocation id) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance instance = player.getAttribute(attribute);
        if (instance != null && instance.getModifier(id) != null) {
            instance.removeModifier(id);
        }
    }

    public static void handleIncomingDamage(
            net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (!state.ratchetEquipped()) {
            return;
        }
        net.minecraft.world.damagesource.DamageSource source = event.getSource();

        if (source.is(net.minecraft.world.damagesource.DamageTypes.FELL_OUT_OF_WORLD)
                || source.is(net.minecraft.world.damagesource.DamageTypes.GENERIC_KILL)) {
            return;
        }

        if (source.is(net.minecraft.world.damagesource.DamageTypes.FALL)) {
            CombatStats stats = TransformerRegistry.byIndex(state.transformerIndex()).stats();
            float distance = player.fallDistance;
            if (distance <= stats.safeFallDistance()) {
                event.setCanceled(true);
                if (distance >= 6.0F) {
                    player.level().playSound(null, player.blockPosition(),
                            net.minecraft.sounds.SoundEvents.ANVIL_LAND,
                            SoundSource.PLAYERS, 0.4F, 0.65F);
                }
            } else {
                event.setAmount((distance - stats.safeFallDistance()) * 0.5F);
            }
            return;
        }

        if (source.is(net.minecraft.tags.DamageTypeTags.IS_EXPLOSION)) {
            if (event.getAmount() >= 55.0F) {
                return;
            }
            ricochet(player, event);
            return;
        }

        net.minecraft.world.entity.Entity direct = source.getDirectEntity();
        if (direct instanceof LaserBoltEntity
                || (direct != null && direct.getType().is(TransformerRegistry.CYBERTRONIAN_PROJECTILE_TAG))) {
            return;
        }
        net.minecraft.world.entity.Entity attacker = source.getEntity();
        if (attacker instanceof RatchetEntity) {
            return;
        }
        if (attacker instanceof Player attackingPlayer) {
            if (attackingPlayer.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()) {
                return;
            }
            if (attackingPlayer.getMainHandItem().is(TransformerRegistry.CYBERTRONIAN_WEAPON_TAG)) {
                return;
            }
        } else if (attacker instanceof LivingEntity living
                && living.getMainHandItem().is(TransformerRegistry.CYBERTRONIAN_WEAPON_TAG)) {
            return;
        }

        ricochet(player, event);
    }

    private static void ricochet(Player player,
                                 net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) {
        event.setCanceled(true);
        DamageDecalSystem.addRicochetDent(player, event.getSource());
        player.level().playSound(null, player.blockPosition(),
                net.minecraft.sounds.SoundEvents.SHIELD_BLOCK, SoundSource.PLAYERS, 0.5F, 1.4F);
        if (player.level() instanceof net.minecraft.server.level.ServerLevel serverLevel) {
            serverLevel.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT,
                    player.getX(), player.getY() + player.getBbHeight() * 0.5D, player.getZ(),
                    6, 0.3D, 0.3D, 0.3D, 0.1D);
        }
    }

    private static void giveBlaster(Player player) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        Item blaster = TransformerRegistry.blasterFor(TransformerRegistry.byIndex(state.transformerIndex()).name());
        if (blaster == null) {
            return;
        }
        Inventory inventory = player.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            if (inventory.getItem(i).is(blaster)) {
                return;
            }
        }
        ItemStack stack = new ItemStack(blaster);
        stack.set(DataComponents.UNBREAKABLE, new Unbreakable(true));
        player.getInventory().add(stack);
    }

    private static void removeBlasters(Player player) {
        Inventory inventory = player.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            if (inventory.getItem(i).getItem() instanceof BlasterItem) {
                inventory.setItem(i, ItemStack.EMPTY);
            }
        }
    }

    private static ItemStack createArmorStack(EquipmentSlot slot) {
        RatchetArmorItem item = switch (slot) {
            case HEAD -> TransformerRegistry.RATCHET_HELMET.get();
            case CHEST -> TransformerRegistry.RATCHET_CHESTPLATE.get();
            case LEGS -> TransformerRegistry.RATCHET_LEGGINGS.get();
            case FEET -> TransformerRegistry.RATCHET_BOOTS.get();
            default -> null;
        };
        if (item == null) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = new ItemStack(item);
        stack.set(DataComponents.UNBREAKABLE, new Unbreakable(true));
        CompoundTag tag = new CompoundTag();
        tag.putInt("Form", 0);
        stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
        return stack;
    }

    private static void armorSetData(Player player, boolean equipped) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        if (state.ratchetEquipped() != equipped) {
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE, state.withRatchetEquipped(equipped));
        }
        syncEnergon(player);
    }

    public static void playSoundAt(Player player, BlockPos pos, net.minecraft.sounds.SoundEvent sound) {
        player.level().playSound(null, pos, sound, SoundSource.BLOCKS, 1.0F, 1.0F);
    }

    public static void writeFormToArmor(Player player, int form) {
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return;
        }
        CompoundTag tag = chest.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        tag.putInt("Form", form);
        chest.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
        player.setItemSlot(EquipmentSlot.CHEST, chest);
    }

    public static void writeCombatToArmor(Player player) {
        ModAttachmentsAndNetwork.TransformerState state = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return;
        }
        CompoundTag tag = chest.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        tag.putInt("Stance", state.combatStance().ordinal());
        tag.putBoolean("Axe", state.axeActive());
        tag.putBoolean("Trailer", state.hasTrailer());
        tag.putString("Transformer", TransformerRegistry.byIndex(state.transformerIndex()).name());
        chest.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
        player.setItemSlot(EquipmentSlot.CHEST, chest);
    }

    public static void playTransformSound(Player player) {
        player.level().playSound(null, player.blockPosition(),
                TransformerRegistry.RATCHET_TRANSFORM_SOUND.get(), SoundSource.PLAYERS, 1.4F, 1.0F);
    }
}
