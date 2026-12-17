package com.example.examplemod;

import com.example.examplemod.client.EnergonHudAndCamera;
import com.example.examplemod.client.ModKeyBindings;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

@Mod(TransformersG1Mod.MODID)
public class TransformersG1Mod {
    public static final String MODID = "transformers_g1";

    public TransformersG1Mod(IEventBus modEventBus) {
        TransformerRegistry.BLOCKS.register(modEventBus);
        TransformerRegistry.ITEMS.register(modEventBus);
        TransformerRegistry.ENTITIES.register(modEventBus);
        TransformerRegistry.BLOCK_ENTITIES.register(modEventBus);
        TransformerRegistry.SOUNDS.register(modEventBus);
        TransformerRegistry.TABS.register(modEventBus);
        ModAttachmentsAndNetwork.ATTACHMENTS.register(modEventBus);

        modEventBus.addListener(ModAttachmentsAndNetwork::registerPayloads);
        modEventBus.addListener(this::registerAttributes);

        NeoForge.EVENT_BUS.addListener(G1Commands::registerCommands);
        NeoForge.EVENT_BUS.addListener(this::onPlayerLogin);
        NeoForge.EVENT_BUS.addListener(this::onPlayerRespawn);
        NeoForge.EVENT_BUS.addListener(this::onPlayerChangedDimension);
        NeoForge.EVENT_BUS.addListener(this::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(CombatSystem::onBlockBreak);
        NeoForge.EVENT_BUS.addListener(CombatSystem::onLeftClickBlock);
        NeoForge.EVENT_BUS.addListener(CombatSystem::onRightClickBlock);
        NeoForge.EVENT_BUS.addListener(CombatSystem::onEntityInteract);
        NeoForge.EVENT_BUS.addListener(CombatSystem::onItemToss);
        NeoForge.EVENT_BUS.addListener(CombatSystem::onIncomingDamage);

        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()) {
            NeoForge.EVENT_BUS.addListener(EnergonHudAndCamera::onClientTick);
            NeoForge.EVENT_BUS.addListener(EnergonHudAndCamera::onCameraAngles);
            NeoForge.EVENT_BUS.addListener(EnergonHudAndCamera::onRenderPlayerPre);
            NeoForge.EVENT_BUS.addListener(EnergonHudAndCamera::onRenderPlayerPost);
            modEventBus.addListener(EnergonHudAndCamera::onRegisterGuiLayers);
            modEventBus.addListener(EnergonHudAndCamera::onRegisterRenderers);
            modEventBus.addListener(EnergonHudAndCamera::onAddLayers);
            modEventBus.addListener(ModKeyBindings::onRegisterKeys);
        }
    }

    private void onPlayerTick(net.neoforged.neoforge.event.tick.PlayerTickEvent.Post event) {
        TransformerActionHandler.enforceRatchetArmor(event.getEntity());
        CombatSystem.tickCooldown(event.getEntity());
    }

    private void registerAttributes(EntityAttributeCreationEvent event) {
        event.put(TransformerRegistry.RATCHET_ENTITY.get(), PathfinderMob.createMobAttributes()
                .add(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH, 100.0D)
                .add(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED, 0.3D)
                .add(net.minecraft.world.entity.ai.attributes.Attributes.FOLLOW_RANGE, 32.0D)
                .add(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE, 8.0D)
                .add(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE, 0.8D)
                .build());
    }

    private void onPlayerLogin(PlayerEvent.PlayerLoggedInEvent event) {
        TransformerActionHandler.syncEnergon(event.getEntity());
    }

    private void onPlayerRespawn(PlayerEvent.PlayerRespawnEvent event) {
        TransformerActionHandler.enforceRatchetArmor(event.getEntity());
        TransformerActionHandler.syncEnergon(event.getEntity());
    }

    private void onPlayerChangedDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        TransformerActionHandler.syncEnergon(event.getEntity());
    }
}
