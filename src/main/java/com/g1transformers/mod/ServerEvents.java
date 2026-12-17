package com.g1transformers.mod;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class ServerEvents {
    private static final Map<UUID, Boolean> BOOSTING = new ConcurrentHashMap<>();
    private static final ResourceLocation SPEED_MOD_ID =
            ResourceLocation.fromNamespaceAndPath(G1TransformersMod.MODID, "alt_mode_speed");

    public static void handleTransformToggle(ModNetwork.TransformTogglePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerData data = player.getData(ModAttachments.DATA);
            if (!data.character().isTransformer()) {
                return;
            }
            setData(player, data.withVehicle(!data.isVehicle()));
            playTransformSound(player, !data.isVehicle());
        });
    }

    public static void handleCycleCharacter(ModNetwork.CycleCharacterPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerCharacter next = player.getData(ModAttachments.DATA).character().next();
            setData(player, new TransformerData(next, false, 0));
            player.displayClientMessage(Component.translatable("message.g1transformers.cycled",
                    Component.translatable(next.translationKey())), true);
        });
    }

    public static void handleSetCharacter(ModNetwork.SetCharacterPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            TransformerCharacter character = TransformerCharacter.byName(payload.character());
            setData(player, new TransformerData(character, false, 0));
            player.displayClientMessage(Component.translatable("message.g1transformers.set",
                    Component.translatable(character.translationKey())), true);
        });
    }

    public static void handleBoost(ModNetwork.BoostPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            Player player = context.player();
            if (payload.active()) {
                BOOSTING.put(player.getUUID(), true);
            } else {
                BOOSTING.remove(player.getUUID());
            }
        });
    }

    public static void onPlayerTick(PlayerTickEvent.Post event) {
        Player player = event.getEntity();
        if (player.level().isClientSide) {
            return;
        }
        TransformerData data = player.getData(ModAttachments.DATA);
        if (data.transformProgress() > 0) {
            player.setData(ModAttachments.DATA, data.tickProgress());
        }
        if (!data.character().isTransformer()) {
            clearVehicleState(player);
            return;
        }
        if (data.isVehicle()) {
            applyVehicleState(player, data.character());
        } else {
            clearVehicleState(player);
        }
    }

    private static void applyVehicleState(Player player, TransformerCharacter character) {
        player.resetFallDistance();
        player.fallDistance = 0.0F;
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed != null) {
            double multiplier = character == TransformerCharacter.OPTIMUS ? 0.6D
                    : character == TransformerCharacter.RATCHET ? 0.35D : 0.0D;
            AttributeModifier existing = speed.getModifier(SPEED_MOD_ID) instanceof AttributeModifier modifier
                    ? modifier : null;
            if (existing != null && existing.amount() != multiplier) {
                speed.removeModifier(SPEED_MOD_ID);
                existing = null;
            }
            if (existing == null && multiplier != 0.0D) {
                speed.addTransientModifier(new AttributeModifier(SPEED_MOD_ID, multiplier,
                        AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            }
        }
        if (character == TransformerCharacter.STARSCREAM) {
            var abilities = player.getAbilities();
            if (!abilities.mayfly || !abilities.flying) {
                abilities.mayfly = true;
                abilities.flying = true;
                player.onUpdateAbilities();
            }
        }
        if (BOOSTING.getOrDefault(player.getUUID(), false)) {
            applyBoost(player, character);
        }
    }

    private static void applyBoost(Player player, TransformerCharacter character) {
        var look = player.getLookAngle();
        if (character == TransformerCharacter.STARSCREAM) {
            player.push(look.x * 0.30D, look.y * 0.30D, look.z * 0.30D);
            player.hurtMarked = true;
            player.level().addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE,
                    player.getX(), player.getY() + 0.4D, player.getZ(),
                    -look.x * 0.4D, -look.y * 0.4D, -look.z * 0.4D);
        } else if (player.onGround()) {
            player.push(look.x * 0.28D, 0.0D, look.z * 0.28D);
            player.hurtMarked = true;
        }
    }

    private static void clearVehicleState(Player player) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed != null) {
            speed.removeModifier(SPEED_MOD_ID);
        }
        var abilities = player.getAbilities();
        if (abilities.mayfly && !player.isCreative()) {
            abilities.mayfly = false;
            abilities.flying = false;
            player.onUpdateAbilities();
        }
    }

    public static void onEntitySize(EntityEvent.Size event) {
        if (!(event.getEntity() instanceof Player player)) {
            return;
        }
        TransformerData data = player.getData(ModAttachments.DATA);
        if (!data.character().isTransformer()) {
            return;
        }
        if (data.isVehicle()) {
            event.setNewSize(EntityDimensions.scalable(1.3F, 0.85F));
        } else {
            event.setNewSize(EntityDimensions.scalable(0.6F, 1.8F));
        }
    }

    public static void onPlayerLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            sync(serverPlayer);
        }
    }

    public static void onPlayerRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            serverPlayer.refreshDimensions();
            sync(serverPlayer);
        }
    }

    public static void onPlayerChangedDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            serverPlayer.refreshDimensions();
            sync(serverPlayer);
        }
    }

    public static void sync(net.minecraft.server.level.ServerPlayer player) {
        TransformerData data = player.getData(ModAttachments.DATA);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new ModNetwork.SyncDataPayload(player.getUUID(), data.character().ordinal(), data.isVehicle()));
    }

    private static void setData(Player player, TransformerData data) {
        player.setData(ModAttachments.DATA, data);
        if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            serverPlayer.refreshDimensions();
            clearVehicleState(serverPlayer);
            BOOSTING.remove(player.getUUID());
            sync(serverPlayer);
        }
    }

    private static void playTransformSound(Player player, boolean toVehicle) {
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                toVehicle ? SoundEvents.PISTON_EXTEND : SoundEvents.PISTON_CONTRACT,
                SoundSource.PLAYERS, 1.0F, 0.7F);
    }

    private static final SuggestionProvider<CommandSourceStack> CHARACTER_SUGGESTIONS =
            (context, builder) -> SharedSuggestionProvider.suggest(
                    java.util.Arrays.stream(TransformerCharacter.VALUES).map(c -> c.animPrefix())::iterator,
                    builder);

    public static void registerCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("transformer")
                .requires(source -> source.hasPermission(0))
                .then(Commands.argument("character", StringArgumentType.word())
                        .suggests(CHARACTER_SUGGESTIONS)
                        .executes(ServerEvents::executeSet)));
    }

    private static int executeSet(CommandContext<CommandSourceStack> context) {
        String name = StringArgumentType.getString(context, "character");
        TransformerCharacter character = TransformerCharacter.byName(name);
        if (!character.animPrefix().equalsIgnoreCase(name)) {
            context.getSource().sendFailure(Component.translatable("message.g1transformers.unknown", name));
            return 0;
        }
        net.minecraft.server.level.ServerPlayer player = context.getSource().getPlayer();
        if (player == null) {
            return 0;
        }
        setData(player, new TransformerData(character, false, 0));
        player.displayClientMessage(Component.translatable("message.g1transformers.set",
                Component.translatable(character.translationKey())), true);
        return 1;
    }

    private ServerEvents() {
    }
}
