package com.g1transformers.mod;

import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;

@Mod(G1TransformersMod.MODID)
public class G1TransformersMod {
    public static final String MODID = "g1transformers";

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MODID, path);
    }

    public G1TransformersMod(IEventBus modEventBus) {
        ModAttachments.ATTACHMENTS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        ModItems.TABS.register(modEventBus);
        modEventBus.addListener(ModNetwork::registerPayloads);

        NeoForge.EVENT_BUS.addListener(ServerEvents::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(ServerEvents::onEntitySize);
        NeoForge.EVENT_BUS.addListener(ServerEvents::onPlayerLogin);
        NeoForge.EVENT_BUS.addListener(ServerEvents::onPlayerRespawn);
        NeoForge.EVENT_BUS.addListener(ServerEvents::onPlayerChangedDimension);
        NeoForge.EVENT_BUS.addListener(ServerEvents::onStartTracking);
        NeoForge.EVENT_BUS.addListener(ServerEvents::registerCommands);
    }
}
